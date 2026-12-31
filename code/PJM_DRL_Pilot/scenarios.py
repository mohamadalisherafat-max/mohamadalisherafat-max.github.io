"""PJM price-change models and a fixed-policy battery experiment."""
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def data(file):
    raw = pd.read_excel(file, sheet_name='Raw Data')
    rows = raw.loc[raw.Day.notna()]
    p = rows['PJM RT LMP'].to_numpy(float)
    if (len(p) != 199 or not np.isfinite(p).all()
            or not pd.to_datetime(rows.Day).diff().iloc[1:].eq(pd.Timedelta(hours=1)).all()):
        raise ValueError('Expected the milestone workbook with 199 consecutive hourly prices')
    return p


def fit(d, start=24):
    """Compare AR lags on identical target hours, with intercept."""
    y = d[start:]
    models = []
    x = np.ones((len(y), 1))
    for k in range(1, start+1):
        x = np.column_stack((x, d[start-k:-k]))
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        sigma = np.std(y-x@beta)
        score = 2*len(y)*np.log(sigma) + 2*(k+2)
        roots = np.roots(np.r_[1., -beta[1:]])
        if np.max(abs(roots)) < 1:
            models.append((score, beta, sigma))
    if not models:
        raise ValueError('No stable AR fit')
    return min(models, key=lambda a:a[0])[1:]


def simulate(train, first, hours, n=1000, seed=42):
    d = np.diff(train)
    beta, sigma = fit(d)
    k = len(beta)-1
    emp_rng, ar_rng = [np.random.default_rng(seq) for seq in np.random.SeedSequence(seed).spawn(2)]
    empirical = emp_rng.choice(d, size=(n,hours-1))
    history = np.empty((n,k+hours-1))
    history[:,:k] = np.diff(np.r_[train,first])[-k:]
    for t in range(k,history.shape[1]):
        history[:,t] = beta[0]+history[:,t-k:t]@beta[:0:-1]+ar_rng.normal(0,sigma,n)
    def rebuild(changes):
        return first + np.column_stack((np.zeros(n), changes.cumsum(axis=1)))
    return {'Empirical':rebuild(empirical), 'AR':rebuild(history[:,k:])}


def dispatch(paths, limits):
    """1 MWh, 1 MW grid-side, initially half full. No forced liquidation."""
    lo, hi = limits
    energy = np.full(len(paths), .5)
    cash = np.zeros(len(paths))
    for p in paths.T:
        buy = np.where(p <= lo, np.minimum(1., (1-energy)/.9), 0.)
        sell = np.where(p >= hi, np.minimum(1., .9*energy), 0.)
        cash += p*(sell-buy)
        energy = np.clip(energy+.9*buy-sell/.9,0,1)
    return cash,energy


def main(file):
    prices = data(file)
    train, test = prices[:160], prices[160:]
    limits = np.quantile(train,[.3,.7])
    print('thresholds',limits,'AR order',len(fit(np.diff(train))[0])-1)
    paths = simulate(train,test[0],len(test))
    paths['Observed'] = test[None,:]
    rows = []
    fig,axes = plt.subplots(2,2,figsize=(11,6),layout='constrained')
    for col,(label,color) in enumerate([('Empirical','#146B68'),('AR','#4258A0')]):
        a = paths[label]
        x = np.arange(len(test))
        low,med,high = np.percentile(a,[5,50,95],axis=0)
        ax = axes[0,col]
        ax.fill_between(x,low,high,color=color,alpha=.16,label='5th–95th percentiles')
        ax.plot(x,med,color=color,label='Median')
        ax.plot(x,test,color='#AD4018',label='Observed')
        ax.set(title=label+' price paths',xlabel='Hour',ylabel='USD/MWh')
        ax.legend(fontsize=8,frameon=False)
        ax = axes[1,col]
        ax.hist(dispatch(a,limits)[0],bins=35,color=color)
        ax.axvline(dispatch(paths['Observed'],limits)[0][0],color='#AD4018',lw=2,label='Observed')
        ax.set(xlabel='Cash flow (USD)',ylabel='Paths')
        ax.legend(frameon=False)
    for row in axes:
        for ax in row:
            ax.spines[['top','right']].set_visible(False)
        for getter,setter in [('get_xlim','set_xlim'),('get_ylim','set_ylim')]:
            bounds = [getattr(ax,getter)() for ax in row]
            for ax in row:
                getattr(ax,setter)(min(v[0] for v in bounds), max(v[1] for v in bounds))
    fig.savefig('validation.png',dpi=180)
    for name,a in paths.items():
        cash,end = dispatch(a,limits)
        print(name,len(a),cash.mean(),cash.std(),np.percentile(cash,[5,95]),end.mean())
        rows.append(pd.DataFrame(dict(model=name,path=np.arange(len(a)),cash_usd=cash,
                                      end_mwh=end,min_price=a.min(1),max_price=a.max(1))))
    pd.concat(rows).to_csv('results.csv',index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('workbook')
    main(parser.parse_args().workbook)
