"""Continuous battery control with shared, fixed evaluation episodes."""
import argparse
from pathlib import Path
import gymnasium as gym
import numpy as np
import pandas as pd
from scenarios import data, simulate


class Dispatch(gym.Env):
    def __init__(self, paths, shaped=False):
        self.paths = np.asarray(paths, float)
        if self.paths.ndim != 2 or min(self.paths.shape)<1 or not np.isfinite(self.paths).all():
            raise ValueError('Expected finite paths by hours')
        self.shaped = shaped
        self.action_space = gym.spaces.Box(-1.,1.,(1,),dtype=np.float32)
        self.observation_space = gym.spaces.Box(
            np.array([.2,-np.inf,-np.inf,0,-1],np.float32),
            np.array([.8,np.inf,np.inf,1,1],np.float32))

    def observe(self):
        i = min(self.i,len(self.p)-1)
        return np.array([self.soc,self.p[i]/50,(self.p[i]-self.p[max(0,i-1)])/20,
                         i/max(1,len(self.p)-1),self.prev],np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.p = self.paths[self.np_random.integers(len(self.paths))]
        self.i, self.soc, self.prev = 0,.5,0.
        return self.observe(), {}

    def step(self, action):
        if self.i >= len(self.p):
            raise gym.error.ResetNeeded('Reset the episode')
        request = float(action[0])
        if not np.isfinite(request):
            raise ValueError('Nonfinite request')
        # Grid-side MW over one hour, with 20–80% operating bounds.
        low = max(-1.,-(self.soc-.2)*.9)
        high = min(1.,(.8-self.soc)/.9)
        a = float(np.clip(request,low,high))
        cash = float(-self.p[self.i]*a)
        penalty = .02*a*a + .05*(a-self.prev)**2 if self.shaped else 0.
        self.soc = float(np.clip(self.soc+(a*.9 if a>=0 else a/.9),.2,.8))
        self.prev = a
        self.i += 1
        return self.observe(), cash-penalty, self.i==len(self.p), False, dict(
            cash=cash, executed=a, soc=self.soc, limited=abs(request-a)>1e-7)


def score(model, path, thresholds):
    env = Dispatch([path])
    obs,_ = env.reset()
    total = limited = throughput = 0
    for p in path:
        if model is None:
            action = [1 if p<=thresholds[0] else -1 if p>=thresholds[1] else 0]
        else:
            action,_ = model.predict(obs,deterministic=True)
        obs,reward,done,_,info = env.step(action)
        total += reward
        throughput += abs(info['executed'])
        limited += info['limited']
    return total, env.soc, throughput, limited


def run(file, steps, seed, folder):
    import torch
    from stable_baselines3 import SAC, TD3
    from stable_baselines3.common.noise import NormalActionNoise
    from stable_baselines3.common.monitor import Monitor
    torch.set_num_threads(1)
    prices = data(file)
    train, test = prices[:160], prices[160:]
    limits = np.quantile(train,[.3,.7])
    bank = np.vstack(list(simulate(train,train[-1],192,n=256,seed=seed).values()))
    sets = simulate(train,test[0],len(test),n=30,seed=1000000+seed)
    sets['Observed'] = test[None,:]
    folder.mkdir(parents=True,exist_ok=False)
    rows = []
    for name,algo in [('threshold',None),('SAC',SAC),('TD3',TD3),('TD3_shaped',TD3)]:
        model = None
        if algo:
            env = Monitor(Dispatch(bank,name=='TD3_shaped'),str(folder/name))
            extras = {}
            if algo is TD3:
                extras['action_noise'] = NormalActionNoise(np.zeros(1),np.array([.3]))
            model = algo('MlpPolicy',env,seed=seed,device='cpu',learning_rate=.0003,
                         learning_starts=min(1000,steps//5),buffer_size=100000,batch_size=128,
                         train_freq=4,gradient_steps=1,policy_kwargs=dict(net_arch=[128,128]),**extras)
            model.learn(steps)
            model.save(folder/name)
        for label,paths in sets.items():
            for i,path in enumerate(paths):
                rows.append([name,label,i,*score(model,path,limits)])
    df = pd.DataFrame(rows,columns=['policy','set','path','cash_usd','end_mwh',
                                     'grid_throughput_mwh','limited_steps'])
    df.to_csv(folder/'episodes.csv', index=False)
    print(df.groupby(['policy','set']).cash_usd.mean().unstack())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('workbook')
    parser.add_argument('--steps',type=int,default=96000)
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--output',type=Path,default=Path('run'))
    args = parser.parse_args()
    run(args.workbook,args.steps,args.seed,args.output)
