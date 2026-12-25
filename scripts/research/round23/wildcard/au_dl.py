"""Gold and silver after March 2025 from LSE Data, 5-minute bars (about 125,000 rows a metal)."""
from lemma.data.lse import client
from pathlib import Path
H=Path(__file__).resolve().parent; c=client()
for s in ('XAU/USD','XAG/USD'):
    for m in ('commodities',):
        try:
            e=c.estimate(m,s,'5m','2025-03-01','2026-12-23'); print(m,s,str(e)[:300]); p=c.download(m,s,'5m','2025-03-01','2026-12-23',format='parquet',dest=str(H/f'data/lse_{s[:3]}.parquet')); print('saved',p); break
        except Exception as e: print(m,s,type(e).__name__,str(e)[:160])
import yfinance as yf, pandas as pd
d=yf.download('000001.SS',start='2008-12-01',end='2026-12-24',progress=False,auto_adjust=False); d.columns=[a[0] for a in d.columns]; d=d[d.Volume.notna()]; pd.DataFrame({'c':d.Close,'v':d.Volume}).to_parquet(H/'data/sse.parquet')
wd=pd.bdate_range('2009-01-01','2026-12-23'); shut=wd.difference(d.index.tz_localize(None) if d.index.tz else d.index); print('Shanghai days a year',d.groupby(d.index.year).size().to_dict()); print('weekdays shut',pd.Series(1,shut).groupby(shut.year).size().to_dict()); print([str(x)[:10] for x in shut if x.year in (2014,2026)])
