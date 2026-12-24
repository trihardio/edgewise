"""USDA AgTransport open data (Socrata, no key). robots.txt read 2026-12-24: /resource/ is open, crawl-delay 1. Each table to data/<name>.parquet."""
import os, sys, io, time, urllib.parse, certifi
from pathlib import Path
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
H = Path(__file__).parent; D = H / "data"; D.mkdir(exist_ok=True); sys.path.insert(0, str(H.parents[1] / "round20"))
import pandas as pd; from net import get
T = {
 "insp": ("sruw-w49i", "date,grain,class,destination,port,sum(mt) as mt", "date,grain,class,destination,port"),
 "sales": ("wnn7-29tu", "date,commodity,country,wkexportscmy,outsalescmy,grosalescmy,netsalescmy,outsalesnmy,netsalesnmy", None),
 "eth": ("age3-8bc4", "date,region,gallons", None),
 "barge_rate": ("deqi-uken", "*", None), "barge_rate1m": ("svms-9yya", "*", None),
 "barge_tons": ("n4pw-9ygw", "date,commodity,lock,tons", None), "nola": ("spd3-ku7f", "date,unloads", None),
 "barge_cnt": ("w6ip-grsn", "date,lock,direction,type,barge_count", None),
 "rail_load": ("tb7q-kn5i", "date,submission_date,railroad,commodity,type,carloads", None),
 "coal_trains": ("5pbv-pd4d", "date,submission_date,railroad,region,loadings_plan,loadings_average", None),
 "railcar_bid": ("cvu8-kpyk", "date,company,near_month,train_type,bid,year_month_bid_for", None),
 "grain_px": ("g92w-8cn7", "date,market_name,market_type,commodity,bid", None),
 "spread": ("an4w-mnp7", "*", None), "vessel": ("vh5k-mnyv", "date,port,in_port,loaded_7_days,due_10_days", None),
 "reefer": ("acar-e3r8", "date,region,origin,destination,commodity,distance,rpm,availability", None),
 "diesel": ("x88w-atzp", "date,region,diesel_price", None),
}
def table(n):
    f = D / f"{n}.parquet"
    if f.exists(): return
    i, sel, grp = T[n]; parts = []; k = 0; N = 100000
    while True:
        q = {"$limit": N, "$offset": k * N, "$order": grp or ":id"}
        if sel != "*": q["$select"] = sel
        if grp: q["$group"] = grp
        raw = get(f"https://agtransport.usda.gov/resource/{i}.csv?" + urllib.parse.urlencode(q), timeout=180); time.sleep(1.5)
        d = pd.read_csv(io.BytesIO(raw), low_memory=False); parts.append(d); k += 1
        if len(d) < N: break
    d = pd.concat(parts, ignore_index=True)
    for c in d.columns:
        if c.endswith("date"): d[c] = pd.to_datetime(d[c])
    d = d[[c for c in d if not c.startswith(":@") and c not in ("od_line", "geocoded_column")]]
    t = f.with_suffix(".part"); d.to_parquet(t); t.replace(f); print(n, d.shape, d.date.min(), d.date.max(), flush=True)
if __name__ == "__main__":
    for n in sys.argv[1:] or T:
        try: table(n)
        except Exception as e: print(n, "FAILED", repr(e)[:200], flush=True)
