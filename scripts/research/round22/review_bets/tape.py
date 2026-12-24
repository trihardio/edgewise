"""The lab's trade tape against Kalshi's own volume field, market by market; and settlement against value."""
import pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; L = H.parent / 'bets/data'; import json
v = pd.Series({x['ticker']: float(x.get('volume_fp') or x.get('volume') or 0) for x in json.loads((H / 'data/markets.json').read_text())})
tr = pd.concat([pd.read_parquet(L / f)[['t', 'time', 'price', 'n', 'side']].assign(f=f) for f in ('truev_old_trades.parquet', 'trades_KXTRUEV.parquet')])
s = tr.groupby('t').n.sum().reindex(v.index).fillna(0); mon = pd.to_datetime(v.index.str.split('-').str[1], format='%y%b%d').strftime('%m')
print('tape volume over Kalshi volume by month', (s.groupby(mon).sum() / v.groupby(mon).sum()).round(3).to_dict(), 'kalshi volume', v.groupby(mon).sum().round().to_dict())
m = pd.read_parquet(H / 'data/markets.parquet'); k = m[m.val.notna()]; print('answers that disagree with value > strike:', int(((k.val > k.K) != (k.res == 'yes')).sum()), 'of', len(k), 'markets without a value', int(m.val.isna().sum()))
b = pd.read_parquet(H / 'data/panel_b.parquet'); from book import bets, usd; b = bets(b, .05); lab = pd.read_csv(L.parent / 'truev_betlist.csv'); lab['us'] = (50 / lab.cost).clip(upper=25) * lab.pl
z = b.assign(us=usd(b)).merge(lab, on='t', how='outer', indicator=True, suffixes=('', '_l')); print(z._merge.value_counts().to_dict(), 'same side', ((z.yesbet == (z.side == 1)) & (z._merge == 'both')).sum(), 'same hour', (z.h == z.k).sum(), 'dollars mine, lab', z.groupby('_merge', observed=True)[['us', 'us_l']].sum().round().to_dict())
