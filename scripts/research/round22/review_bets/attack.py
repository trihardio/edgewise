"""Attacks on the rebuild: carried quotes, size really traded, bar timing, gaps in the listing, few days, luck."""
from pathlib import Path
import numpy as np, pandas as pd
from book import bets, daily, stats, line, usd
from run1 import chain, chainrun
D = Path(__file__).resolve().parent / 'data'; LAB = Path(__file__).resolve().parents[1] / 'bets' / 'data'
p = pd.read_parquet(D / 'panel_b.parquet'); q = pd.read_parquet(D / 'quotes.parquet')

print('1. Are carried quotes true? open of a candle against the close of the candle before it')
z = q.sort_values(['t', 'ts']); g = z.groupby('t'); z['pb'] = g.bid.shift(); z['pa'] = g.ask.shift(); z['gap'] = (z.ts - g.ts.shift()) / 3600
z = z.dropna(subset=['pb']); same = (z.bid_o == z.pb) & (z.ask_o == z.pa)
print('   same, by hours between:', same.groupby(pd.cut(z.gap, [0, 1, 2, 5, 100])).agg(['mean', 'size']).round(3).T.to_dict())

b = bets(p, .05); b['mon'] = pd.to_datetime(b.d0, unit='s').dt.month
print('2. age of the quote at the bet (hours)', line(b[b.age <= 0]), '| older', line(b[b.age > 0]))
print('   spread at the bet: middle', round((b.ask - b.bid).median(), 3), 'by month', (b.ask - b.bid).groupby(b.mon).median().round(3).to_dict())

print('3. Listing gaps: days since the last value'); print(b.groupby(b.n.clip(upper=4)).pnl.agg(['size', 'mean', 'sum']).round(3).to_string())
ev = np.sort(p.d0.unique()); gd = np.diff(ev) / 86400; print('   gaps over 4 days:', [(str(pd.to_datetime(ev[i], unit='s').date()), int(gd[i])) for i in np.where(gd > 4)[0]])
print('   without n > 2:', line(bets(p[p.n <= 2], .05)))

print('4. Few days: share of the profit from the best days'); d = daily(b); s = d.sort_values(ascending=False)
print('   total', round(d.sum()), 'best 5 days', round(s[:5].sum()), 'best 10', round(s[:10].sum()), 'median day', round(d.median(), 1))

print('5. Real trades'); L = [pd.read_parquet(LAB / f'{f}.parquet') for f in ('truev_old_trades', 'trades_KXTRUEV')]
for x in L: print('   ', x.shape, x.iloc[0].to_dict())
