"""One-minute quotes for the 30 minutes after every bet of the frozen rule and of the rolling chain."""
import json, urllib.error
import pandas as pd
from fetch import get, save, H
from book import bets, daily
from run1 import chain
p = pd.read_parquet(H / 'panel_b.parquet'); hist = {m['ticker']: m['hist'] for m in json.loads((H / 'markets.json').read_text(encoding='utf-8'))}
B = {f'{n}{e}': bets(p.dropna(subset=[n]), e / 100, n) for n in ('p', 'b') for e in (3, 5, 10)}; _, pick = chain({k: daily(b) for k, b in B.items()})
mon = lambda b: pd.to_datetime(b.d0, unit='s').dt.to_period('M').astype(str)
roll = pd.concat([B[k][mon(B[k]) == m] for m, k in pick.items()]); roll.to_parquet(H / 'bets_rolling.parquet'); B['p5'].to_parquet(H / 'bets_frozen.parquet')
need = sorted({(r.t, int(r.T)) for b in (roll, B['p5']) for r in b.itertuples()}); out = {}; print(len(need), pick, flush=True)
for i, (t, T) in enumerate(need):
    u = f'/historical/markets/{t}/candlesticks' if hist[t] else f'/series/KXTRUEV/markets/{t}/candlesticks'
    try: out[f'{t}|{T}'] = get(u, start_ts=T, end_ts=T + 1800, period_interval=1).get('candlesticks') or []
    except urllib.error.HTTPError as e: print(t, e.code); out[f'{t}|{T}'] = None
    if i % 200 == 0: save(out, 'minutes.json'); print(i, flush=True)
save(out, 'minutes.json'); print('done', len(out), sum(v is None for v in out.values()), sum(bool(v) for v in out.values()))
