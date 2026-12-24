"""How soon after the open the bets fall."""
import pandas as pd
from book import D
for n in ('frozen', 'rolling'): b = pd.read_parquet(D / f'bets_{n}.parquet'); print(n, len(b), 'bets by hour UTC', b.h.value_counts().sort_index().to_dict())
p = pd.read_parquet(D / 'panel_b.parquet'); print('panel rows by hour', p.h.value_counts().sort_index().head(4).to_dict()); q = pd.read_parquet(D / 'quotes.parquet'); m = pd.read_parquet(D / 'markets.parquet').set_index('t'); f = q.groupby('t').ts.min(); print('hours from open to first candle', ((f - m.op.reindex(f.index)) / 3600).round(1).value_counts().head(5).to_dict())
p['spread'] = p.ask - p.bid; print('spread by hour: middle, share under 20c'); print(p[p.h <= 5].groupby('h').spread.agg(['median', lambda s: round((s < .2).mean(), 2), 'size']).to_string())
b = pd.read_parquet(D / 'bets_frozen.parquet'); print('bets by hour: spread at the bet, c a bet', b.assign(s=b.ask - b.bid).groupby(b.h.clip(upper=6)).agg(s=('s', 'median'), pnl=('pnl', 'mean'), n=('pnl', 'size'), vol=('vol', 'median')).round(3).to_string())
