"""Rebuild results: frozen rule, blend, rolling choice of the setting. Reads data/panel.parquet (rebuild.py)."""
from pathlib import Path
import numpy as np, pandas as pd
from book import bets, daily, stats, line, usd
D = Path(__file__).resolve().parent / 'data'; pd.set_option('display.width', 250)
lg = lambda x: np.log(x / (1 - x))


def logit_fit(X, y, l2=1.0, it=25):
    w = np.array([0.0, 0.5, 0.5]); P = np.eye(3) * l2; w0 = w.copy()
    for _ in range(it):
        q = 1 / (1 + np.exp(-X @ w)); g = X.T @ (q - y) + P @ (w - w0); H = (X * (q * (1 - q))[:, None]).T @ X + P; w = w - np.linalg.solve(H, g)
    return w


def blend(p, warm=15, weight_by_day=True):
    """Chance from quote and copper together; weights from index days that were settled before the day began."""
    mid = ((p.bid + p.ask) / 2).clip(.01, .99); X = np.c_[np.ones(len(p)), lg(mid), lg(p.p.clip(.001, .999))]
    two = ((p.ask - p.bid) < .5) & p.yes.notna(); out = np.full(len(p), np.nan); d = p.d0.values; W = []
    for x in np.unique(d):
        tr = two.values & (d < x - 2 * 86400); n = len(np.unique(d[tr]))      # two days back: surely settled
        if n < warm: continue
        w = logit_fit(X[tr], p.yes.values[tr]); W.append((x, *w)); i = d == x; out[i] = 1 / (1 + np.exp(-X[i] @ w))
    return out, pd.DataFrame(W, columns=['d0', 'a', 'quote', 'copper'])


def chain(tab, start='2026-06-01'):
    """tab: {setting: daily dollars}. Every month the setting that earned most in all earlier months."""
    a = pd.DataFrame(tab).fillna(0.0); a = a.reindex(pd.bdate_range(a.index.min(), a.index.max()).union(a.index), fill_value=0.0); out = []; pick = {}
    for mth in pd.period_range(start, a.index.max(), freq='M'):
        past = a[a.index < mth.start_time]; s = past.sum().idxmax(); pick[str(mth)] = s; out.append(a.loc[a.index.to_period('M') == mth, s])
    return pd.concat(out), pick


def chainrun(p, **k):
    tab = {f'{n}{e}': daily(bets(p.dropna(subset=[n]), e / 100, n, **k)) for n in ('p', 'b') for e in (3, 5, 10)}
    return chain(tab)


if __name__ == '__main__':
    p = pd.read_parquet(D / 'panel.parquet'); p['b'], W = blend(p); p.to_parquet(D / 'panel_b.parquet')
    print('days', p.d0.nunique(), pd.to_datetime(p.d0.min(), unit='s'), pd.to_datetime(p.d0.max(), unit='s')); print(W.iloc[::20].round(2).to_string())
    for nm, k in {'frozen 5c': {}, 'an hour later': dict(lag=1), '3c worse': dict(worse=.03), 'fee twice': dict(fee=2), 'quote under 1h old': dict(maxage=0.01)}.items():
        b = bets(p, .05, **k); print(f'{nm:20s}', line(b)); print('   ', {k: v for k, v in stats(daily(b), '2026-04-17').items()})
    b = bets(p, .05); mo = pd.to_datetime(b.d0, unit='s').dt.month; print('by month c', (100 * b.pnl.groupby(mo).mean()).round(1).to_dict(), 'bets', b.groupby(mo).size().to_dict())
    print('by days since last value', b.groupby('n').pnl.agg(['size', 'mean']).round(3).T.to_dict()); print('by hour', (100 * b.groupby(pd.cut(b.h, [0, 1, 3, 6, 12, 18, 23])).pnl.mean()).round(1).to_dict(), b.groupby(pd.cut(b.h, [0, 1, 3, 6, 12, 18, 23])).size().to_dict())
    print('YES bets', line(b[b.yesbet])); print('NO bets', line(b[~b.yesbet]))
    x = p.dropna(subset=['b']); print('blend 5c', line(bets(x, .05, 'b'))); print('blend 5c hour later', line(bets(x, .05, 'b', lag=1)))
    for nm, k in {'ROLLING': {}, 'ROLLING hour later': dict(lag=1), 'ROLLING 3c worse': dict(worse=.03), 'ROLLING fee twice': dict(fee=2)}.items():
        s, pk = chainrun(p, **k); print(nm, stats(s, '2026-06-01'), pk if nm == 'ROLLING' else ''); s.to_frame('usd').to_csv(D / (nm.replace(' ', '_') + '.csv'))
