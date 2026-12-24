"""Is the lab's copper table stamped at the start or the end of the hour?"""
import json, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; r = json.loads((H / 'data/HG_yahoo.json').read_text())['chart']['result'][0]
mine = pd.Series(r['indicators']['quote'][0]['close'], index=pd.to_datetime(r['timestamp'], unit='s')).dropna()
for f in ('hg_1h', 'hg_1h_2y'):
    l = pd.read_parquet(H.parent / 'bets/data' / f'{f}.parquet')['HG=F'].dropna(); l.index = pd.DatetimeIndex(l.index).tz_localize(None)
    for k in (-1, 0, 1, 2):
        z = pd.concat([l, mine.rename('m').set_axis(mine.index + pd.Timedelta(hours=k))], axis=1).dropna(); print(f, 'lab stamp = bar start +', k, 'h: equal', round((abs(z.iloc[:, 0] - z.m) < 1e-6).mean(), 3), len(z))
