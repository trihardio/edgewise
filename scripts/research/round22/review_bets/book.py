"""The bets and the account. One bet a strike, at the first hour whose chance beats price + fee by the edge."""
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent / 'data'


def bets(p, edge=0.05, prob='p', h0=1, h1=23, fee=1.0, lag=0, worse=0.0, maxage=None):
    """lag: hours between the signal and the fill (at the quote of that later hour); worse: added to the price paid."""
    z = p[(p.h >= h0) & (p.h <= h1)].sort_values(['t', 'T'])
    if maxage is not None: z = z[z.age <= maxage]
    ay, an, pr = z.ask.values, 1 - z.bid.values, z[prob].values
    F = lambda c: 0.07 * c * (1 - c)
    ey = np.where((ay > 0) & (ay < 1), pr - ay - F(ay), -9); en = np.where((an > 0) & (an < 1), 1 - pr - an - F(an), -9)
    z = z.assign(yesbet=ey >= en, e=np.maximum(ey, en)); b = z[z.e > edge].groupby('t', as_index=False).first()
    if lag:
        r = p[['t', 'T', 'bid', 'ask', 'age']].rename(columns=dict(bid='b2', ask='a2', age='age2')); b['T2'] = b['T'] + 3600 * lag
        b = b.merge(r, left_on=['t', 'T2'], right_on=['t', 'T'], suffixes=('', '_r')); b['bid'], b['ask'] = b.b2, b.a2
    c = np.where(b.yesbet, b.ask, 1 - b.bid) + worse
    ok = (c > 0) & (c < 1) & b.yes.notna().values; b, c = b[ok].copy(), c[ok]
    win = np.where(b.yesbet, b.yes, 1 - b.yes); b['c'] = c; b['win'] = win; b['fee'] = fee * F(c); b['pnl'] = win - c - b.fee
    return b


def usd(b, cap=25, money=50): return np.minimum(cap, np.floor(money / b.c)) * b.pnl


def daily(b, **k):
    s = usd(b, **k).groupby(b.d0).sum(); s.index = pd.to_datetime(s.index, unit='s'); return s


def stats(s, start=None, end=None, base=1000.0):
    ix = pd.bdate_range(start or s.index.min(), end or s.index.max()); a = s.reindex(ix.union(s.index), fill_value=0.0) / base
    eq = a.cumsum(); mm = a.groupby(a.index.to_period('M')).sum(); ww = a.groupby(a.index.to_period('W')).sum(); act = a[a != 0]
    dd_fixed = (eq.cummax().clip(lower=0) - eq).max(); w = 1 + eq; dd = (1 - w / w.cummax().clip(lower=1)).max()
    return dict(total=round(100 * a.sum(), 1), pace=round(100 * a.mean() * 252, 0), sharpe=round(a.mean() / a.std() * 252 ** .5, 2), dd=round(100 * dd, 1),
        dd_of_start=round(100 * dd_fixed, 1), days=len(a), active=len(act), green_all=round(100 * (a > 0).mean()), green_act=round(100 * (act > 0).mean()), weeks=round(100 * (ww > 0).mean()),
        months=f'{(mm > 0).sum()}/{len(mm)}', worst=round(100 * a.min(), 1), by=' '.join(f'{k.month}:{100 * v:+.1f}' for k, v in mm.items()))


def line(b):
    if not len(b): return 'no bets'
    g = b.groupby('d0').pnl.sum(); n = b.groupby('d0').size(); dm = g / 1; r = b.pnl.mean()
    # t over days: the day's sum of (result - average) as one observation
    u = (b.pnl - r).groupby(b.d0).sum(); t = r * len(b) / np.sqrt((u ** 2).sum())
    return f'{len(b)} bets {b.d0.nunique()} days hit {100 * b.win.mean():.1f}% price {b.c.mean():.3f} {100 * r:+.2f}c day-t {t:.1f}'
