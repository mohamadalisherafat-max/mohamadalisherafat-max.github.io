"""Continuous grid-side dispatch. Positive actions import power in MW."""
import gymnasium as gym
import numpy as np


class BatteryArbitrageEnv(gym.Env):
    def __init__(self, prices, R_max=1., P_chg_max=.1, P_dis_max=.1, eta=.9,
                 dt=1., initial_mwh=0.):
        super().__init__()
        self.prices = np.array(prices, dtype=np.float32)
        if self.prices.ndim != 1 or not self.prices.size or not np.isfinite(self.prices).all():
            raise ValueError("Provide one finite price per interval")
        params = [R_max, P_chg_max, P_dis_max, eta, dt, initial_mwh]
        if (not np.isfinite(params).all() or min(params[:5]) <= 0 or eta > 1
                or not 0 <= initial_mwh <= R_max):
            raise ValueError("Invalid battery parameters")
        self.R_max, self.P_chg_max, self.P_dis_max, self.eta, self.dt, self.initial = map(float, params)
        self.T = len(self.prices)
        self.t = None
        self.action_space = gym.spaces.Box(-self.P_dis_max, self.P_chg_max, (1,), dtype=np.float32)
        self.observation_space = gym.spaces.Box(
            np.array([0, -np.inf], np.float32), np.array([R_max, np.inf], np.float32))

    def _obs(self):
        return np.array([self.R, self.prices[min(self.t, self.T-1)]], np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.t, self.R = 0, self.initial
        return self._obs(), {}

    def step(self, action):
        if self.t is None or self.t >= self.T:
            raise gym.error.ResetNeeded("Call reset before starting another episode")
        action = np.asarray(action, dtype=float)
        if action.shape != (1,) or not np.isfinite(action).all():
            raise ValueError("Expected one finite power request")
        # Limit the trade before settlement. Losses apply separately in each direction.
        upper = min(self.P_chg_max, (self.R_max-self.R)/(self.eta*self.dt))
        lower = -min(self.P_dis_max, self.R*self.eta/self.dt)
        power = float(np.clip(action[0], lower, upper))
        energy = power*self.dt
        reward = -float(self.prices[self.t])*energy
        change = energy*self.eta if energy >= 0 else energy/self.eta
        self.R = float(np.clip(self.R + change, 0, self.R_max))
        self.t += 1
        return self._obs(), reward, self.t == self.T, False, dict(executed_mw=power)
