"""LSE Data (free key already in the app): world economic calendar with consensus, and 5-minute futures bars.  f_lse.py cal | bars"""
import sys, time, json, net, pandas as pd
from lemma.data import lse
c = lse.client(); D = net.D / "lse"; D.mkdir(exist_ok=True)
def cal():
    f = D / "calendar.parquet"
    print(c.reference_estimate("economic_calendar", start="2016-12-23", end="2026-12-31"))
    c.reference_export("economic_calendar", start="2016-12-23", end="2026-12-31", dest=str(f))
    d = pd.read_parquet(f); print(len(d), d.columns.tolist()); print(d.region_code.value_counts().to_dict())
def bars():
    for s in ("NATGAS", "CRUDEOIL", "CORN", "SOYBEANS"):
        for y in range(2017, 2027):
            f = D / f"{s}_{y}.parquet"
            if f.exists(): continue
            for k in range(3):
                try:
                    c.download("futures", s, "5m", f"{y}-01-01", f"{y}-12-31" if y < 2026 else "2026-12-21", dest=str(f)); d = pd.read_parquet(f); print(s, y, len(d), d.columns.tolist() if y == 2017 else "", flush=True); break
                except Exception as e: print(s, y, repr(e)[:160], flush=True); time.sleep(15)
            time.sleep(2)
globals()[sys.argv[1]]()
