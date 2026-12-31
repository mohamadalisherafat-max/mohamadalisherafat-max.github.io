"""Run from the command line with the milestone workbook path."""
import argparse
import numpy as np
import pandas as pd
from battery_env import BatteryArbitrageEnv


def rollout(prices, thresholds=None, seed=0):
    env = BatteryArbitrageEnv(prices)
    env.action_space.seed(seed)
    obs, _ = env.reset(seed=seed)
    rows = []
    for hour in range(env.T):
        soc, p = obs
        if thresholds is None:
            request = float(env.action_space.sample()[0])
        else:
            lo, hi = thresholds
            request = env.P_chg_max if p <= lo else -env.P_dis_max if p >= hi else 0.
        obs, cash, done, _, info = env.step([request])
        rows.append((hour, p, soc, request, info['executed_mw'], env.R, cash))
        if done:
            break
    frame = pd.DataFrame(rows, columns=['hour','price','start_mwh','requested_mw',
                                        'executed_mw','end_mwh','cash_usd'])
    frame['cumulative_usd'] = frame.cash_usd.cumsum()
    return frame


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('workbook')
    p = pd.read_excel(parser.parse_args().workbook, sheet_name='Raw Data',
                      nrows=192)['PJM RT LMP'].to_numpy(np.float32)
    if len(p) != 192 or not np.isfinite(p).all():
        raise ValueError('Expected 192 valid prices')
    for label, train, test in [('reference', p, p), ('holdout', p[:144], p[144:])]:
        limits = np.quantile(train, [.3, .7])
        result = rollout(test, limits)
        result.to_csv(label+'.csv', index=False)
        print(label, limits, result.cash_usd.sum(), result.end_mwh.iloc[-1])
    runs = [rollout(p[144:], seed=i) for i in range(100)]
    baseline = pd.DataFrame([(i, r.cash_usd.sum(), r.end_mwh.iloc[-1])
                             for i, r in enumerate(runs)], columns=['seed','cash_usd','end_mwh'])
    baseline.to_csv('random.csv', index=False)
    print(baseline.mean())
