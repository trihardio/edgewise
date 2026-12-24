"""Fills: what real takers got, what a book costs to walk, bar timing, luck, settings, and the lab's own series beside mine."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from book import bets, daily, stats, line
from run1 import chain
from rebuild import yahoo
D = Path(__file__).resolve().parent / 'data'; LAB = Path(__file__).resolve().parents[1] / 'bets'
p = pd.read_parquet(D / 'panel_b.parquet'); short = lambda s: {k: s[k] for k in ('total', 'pace', 'sharpe', 'dd', 'green_all', 'green_act', 'weeks', 'months', 'worst', 'by')}
SET = [(n, e) for n in ('p', 'b') for e in (3, 5, 10)]; B = {f'{n}{e}': bets(p.dropna(subset=[n]), e / 100, n) for n, e in SET}
_, pick = chain({k: daily(b) for k, b in B.items()})
mon = lambda b: pd.to_datetime(b.d0, unit='s').dt.to_period('M').astype(str)
roll = pd.concat([b[mon(b) == m] for m, k in pick.items() for b in [B[k]]]); roll['mon'] = mon(roll)

print('A. Yahoo bar timing: hourly copper change against Binance COPPERUSDT, shifted by hours')
c = pd.read_parquet(LAB / 'data' / 'perp_COPPERUSDT.parquet'); print('  ', c.shape, c.index[0], list(c.columns)[:6])
tc = c.index if isinstance(c.index, pd.DatetimeIndex) else pd.to_datetime(c[[x for x in c.columns if 't' in x.lower()][0]], unit='s')
col = [x for x in c.columns if x in ('c', 'close')][0]; s = pd.Series(np.log(c[col].astype(float).values), index=pd.DatetimeIndex(tc).tz_localize(None).astype('datetime64[s]').astype('int64'))
y = yahoo('HG').diff().dropna()
for lag in (-1, 0, 1):
    T = y.index.values + 3600 * lag; i = np.searchsorted(s.index.values, T, side='left') - 1; j = np.searchsorted(s.index.values, T - 3600, side='left') - 1; ok = (j > 0) & (T <= s.index.max())
    print('   shift', lag, 'corr', round(np.corrcoef(y.values[ok], s.values[i[ok]] - s.values[j[ok]])[0, 1], 3), ok.sum())

print('B. Lab series beside mine'); lab = pd.read_csv(LAB / 'returns_truev_rolling.csv', parse_dates=['date']).set_index('date').ret; me = daily(roll) / 1000
z = pd.concat([lab, me], axis=1).fillna(0); print('   lab', short(stats(lab * 1000, '2026-06-01')), '\n   corr', round(z.corr().iloc[0, 1], 3), 'picks', pick, line(roll))

print('C. Only what other takers really took at our price or better after the signal')
tr = pd.concat([pd.read_parquet(LAB / 'data' / f)[['t', 'time', 'price', 'n', 'side']] for f in ('truev_old_trades.parquet', 'trades_KXTRUEV.parquet')]).drop_duplicates()
tr['ts'] = (pd.to_datetime(tr.time) - pd.Timestamp(0)) / pd.Timedelta(seconds=1); G = {t: x for t, x in tr.groupby('t')}
print('   trades', len(tr), tr.time.min(), tr.time.max(), 'months', pd.to_datetime(tr.time).dt.month.value_counts().sort_index().to_dict())


def took(b, hours, extra=0.0):
    out = np.zeros(len(b))
    for i, r in enumerate(b.itertuples()):
        x = G.get(r.t)
        if x is None: continue
        x = x[(x.ts > r.T) & (x.ts <= r.T + 3600 * hours) & (x.side == ('yes' if r.yesbet else 'no'))]; cost = x.price if r.yesbet else 1 - x.price
        out[i] = x.n[cost <= r.c + extra + 1e-9].sum()
    return out


for nm, b in (('frozen', B['p5']), ('rolling', roll)):
    for hours, extra in ((1, 0), (2, 0), (2, .03), (6, 0)):
        v = np.minimum(25, np.floor(took(b, hours, extra))); u = v * (b.pnl - extra); d = u.groupby(b.d0).sum(); d.index = pd.to_datetime(d.index, unit='s')
        print(f'   {nm} within {hours}h, {100 * extra:.0f}c worse: bets with a fill {(v > 0).mean():.2f}, contracts {v.sum():.0f} of {25 * len(b)}, {100 * u.sum() / max(v.sum(), 1):+.1f}c a contract, dollars {u.sum():.0f}, day t {d.sum() / np.sqrt((d ** 2).sum()):.1f}', {k: round(x) for k, x in u.groupby(mon(b)).sum().items()})

print('D. What 25 contracts cost beyond the best price, 24 December books')
R = []
for l in open(LAB / 'data' / 'live3_1224_2047.jsonl', encoding='utf-8'):
    for t, (yes, no) in json.loads(l)['books'].items():
        for side, bk in (('yes', no), ('no', yes)):        # buying YES takes the resting NO bids
            pr = sorted(((1 - float(a), float(n)) for a, n in bk)); left, pay = 25.0, 0.0
            if not pr: continue
            for a, n in pr:
                k = min(left, n); pay += k * a; left -= k
                if left <= 0: break
            R.append((t, side, pr[0][0], pr[0][1], pay / (25 - left) - pr[0][0], 25 - left))
R = pd.DataFrame(R, columns='t side best size extra got'.split()); R = R[R.best.between(.05, .95)]
print('   rows', len(R), 'size at best: middle', R['size'].median(), 'share with 25 or more', round((R['size'] >= 25).mean(), 2), 'extra cost for 25: middle', round(R.extra.median(), 3), 'mean', round(R.extra.mean(), 3), '90%', round(R.extra.quantile(.9), 3)); print(R.groupby('side')[['size', 'extra']].agg(['median', 'mean']).round(3).to_string())

print('E. Settings: each one alone, June to December');
for k, b in B.items(): print('  ', k, line(b), '| from June', short(stats(daily(b)['2026-06-01':], '2026-06-01'))['total'])
a = sum(daily(b) for b in B.values()) if False else pd.concat([daily(b) for b in B.values()], axis=1).fillna(0).mean(axis=1); print('   average of the six', short(stats(a['2026-06-01':], '2026-06-01')))
s, pk = chain({k: daily(b) for k, b in B.items() if k[0] == 'p'}); print('   copper only chain', short(stats(s, '2026-06-01')), pk)

print('F. Luck: the copper move of another day (same hour, same number of days back), 200 draws, frozen rule')
rng = np.random.default_rng(1); mv = p.drop_duplicates(['d0', 'h'])[['d0', 'h', 'n', 'F', 'last', 's']].copy(); mv['mv'] = mv.F - mv['last']; from scipy.stats import norm; res = []
for _ in range(200):
    ds = mv.d0.unique(); perm = dict(zip(ds, rng.permutation(ds))); m2 = mv[['d0', 'h', 'mv']].rename(columns=dict(d0='o', mv='mo')); x = p[['d0', 'h']].assign(o=p.d0.map(perm)).merge(m2, on=['o', 'h'], how='left').mo.fillna(0).values
    pp = p.assign(q=norm.cdf((p['last'] + x - np.log(p.K)) / p.s)); b = bets(pp, .05, 'q'); res.append(100 * b.pnl.mean())
print('   swapped', np.round([np.mean(res), np.max(res)], 1)); pp = p.assign(q=norm.cdf((p['last'] - np.log(p.K)) / p.s)); print('   no copper at all', line(bets(pp, .05, 'q')))
