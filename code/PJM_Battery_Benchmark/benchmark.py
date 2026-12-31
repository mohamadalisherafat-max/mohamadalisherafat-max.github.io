"""One-hour PJM battery dispatch. Binary 1 MWh storage, initially full."""
import argparse
import numpy as np
import pandas as pd

ETA = 0.9
H = 192


def tune(prices):
    buy, sell = np.triu_indices(90, 1)
    buy, sell = buy + 10, sell + 10
    full = np.ones(len(buy), dtype=bool)
    cash = np.zeros(len(buy))
    for p in prices[:-1]:
        charge = ~full & (p <= buy)
        discharge = full & (p >= sell)
        cash += p * (ETA * discharge - charge / ETA)
        full = (full | charge) & ~discharge
    cash += prices[-1] * ETA * full
    i = cash.argmax()
    return int(buy[i]), int(sell[i]), float(cash[i])


def basis(p, e):
    return np.stack([np.ones_like(p), p, e, p * e, p**2], axis=-1)


def fit(train, horizon=H, seed=42, step=0.3):
    """Fit tabular DP and regression ADP using the same price-change distribution."""
    rng = np.random.default_rng(seed)
    lo, hi = train.min(), train.max()
    counts, edges = np.histogram(np.diff(train), bins=50)
    prob = counts / counts.sum()
    delta = (edges[:-1] + edges[1:]) / 2
    grid = np.linspace(lo, hi, max(2, int(np.ceil((hi-lo)/step))+1))

    def future(p, gap):
        # Expected marginal value of one stored MWh.
        return np.interp(np.asarray(p)[..., None] + delta, grid, gap) @ prob

    table = np.zeros((horizon, len(grid)))
    weights = np.zeros((horizon, 5))
    # Mandatory liquidation at the final observed price.
    table[-1] = ETA * grid
    weights[-1, 3] = ETA
    for t in reversed(range(horizon - 1)):
        f = future(grid, table[t+1])
        table[t] = np.maximum(ETA * grid, f) - np.maximum(0, f - grid / ETA)
        p = rng.uniform(lo, hi, 200)
        e = rng.integers(0, 2, len(p))
        nxt = np.clip(p[:, None] + delta, lo, hi)
        w = weights[t+1]
        empty = (w[0] + w[1]*nxt + w[4]*nxt**2) @ prob
        extra = (w[2] + w[3]*nxt) @ prob
        y = empty + np.where(e, np.maximum(ETA*p, extra), np.maximum(0, extra-p/ETA))
        weights[t] = np.linalg.lstsq(basis(p, e), y, rcond=None)[0]

    def dp(t, p):
        return future(p, table[t+1])

    def adp(t, p):
        w = weights[t+1]
        return w[2] + w[3] * (np.clip(p + delta, lo, hi) @ prob)

    return dp, adp


def simulate(prices, limits=None, marginal=None):
    full = True
    rows = []
    for t, p in enumerate(prices):
        if t == len(prices)-1:
            target = False
        elif limits is not None:
            target = p < limits[1] if full else p <= limits[0]
        else:
            value = marginal(t, p)
            target = value >= ETA*p if full else value > p/ETA
        flow = int(target) - int(full)
        cash = p * (ETA * max(-flow, 0) - max(flow, 0) / ETA)
        rows.append((t, p, int(full), int(target), cash))
        full = target
    return pd.DataFrame(rows, columns=['hour','price','start_mwh','end_mwh','cash_usd'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook')
    args = parser.parse_args()
    raw = pd.read_excel(args.workbook, sheet_name='Raw Data', nrows=H)
    prices = raw['PJM RT LMP'].to_numpy(float)
    if len(prices) != H or not np.isfinite(prices).all():
        raise ValueError('Need 192 finite hourly PJM RT LMP observations')
    print("Full sample reference", tune(prices))
    train, test = prices[:144], prices[144:]
    a, b, score = tune(train)
    print(f'Training thresholds {a}/{b}, cash flow {score:.2f}')
    dp, adp = fit(train, len(test))
    results = {}
    for name, options in [('threshold', dict(limits=(a,b))), ('DP', dict(marginal=dp)),
                          ('ADP', dict(marginal=adp))]:
        frame = simulate(test, **options)
        print(name, round(frame.cash_usd.sum(), 2))
        results[name] = frame
    pd.concat(results, names=['strategy','row']).droplevel('row').to_csv('evaluation.csv')
