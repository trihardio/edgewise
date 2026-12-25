from lemma.data.lse import client
from pathlib import Path
import time
H=Path(__file__).resolve().parent; c=client()
for s in ('XAU/USD','XAG/USD'):
    o=H/f'data/lse_{s[:3]}.parquet'
    for k in range(12):
        if o.exists(): break
        try: print(s,'saved',c.download('commodities',s,'5m','2025-03-01','2026-12-23',format='parquet',dest=str(o)),flush=True)
        except Exception as e: print(s,type(e).__name__,str(e)[:140],flush=True); time.sleep(12)
