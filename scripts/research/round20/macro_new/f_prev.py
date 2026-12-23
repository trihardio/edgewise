"""GFS forecasts as they stood 1-7 days before (Open-Meteo previous-runs API, from 24 March 2021). Lead L for UTC day D comes from runs started about day D-L, so all of it is known by 05:00 UTC on D-L+1.
f_prev.py gas | crop"""
import json, sys, net, pandas as pd, numpy as np
GAS = dict(chicago=(41.88, -87.63), newyork=(40.71, -74.0), boston=(42.36, -71.06), philadelphia=(39.95, -75.16), detroit=(42.33, -83.05), minneapolis=(44.98, -93.27), atlanta=(33.75, -84.39), dallas=(32.78, -96.8), denver=(39.74, -104.99), losangeles=(34.05, -118.24), stlouis=(38.63, -90.2), pittsburgh=(40.44, -79.99))
CROP = dict(iowa=(42.0, -93.6), illinois=(40.0, -89.2), nebraska=(41.0, -98.0), indiana=(40.3, -86.5), kansas=(38.3, -98.6), matogrosso=(-12.6, -55.7), parana=(-24.5, -53.0), pampas=(-33.9, -61.5), sulminas=(-21.5, -45.5), soubre=(5.8, -6.6))
def grab(P, vars, tag):
    o = []
    for k, (a, b) in P.items():
        for y in range(2021, 2027):
            s, e = (f"{y}-01-01" if y > 2021 else "2021-03-23"), (f"{y}-12-31" if y < 2026 else "2026-12-22")
            h = ",".join(f"{v}_previous_day{i}" for v in vars for i in range(1, 8))
            u = f"https://previous-runs-api.open-meteo.com/v1/forecast?latitude={a}&longitude={b}&hourly={h}&models=gfs_seamless&timezone=UTC&start_date={s}&end_date={e}"
            try: j = json.loads(net.get(u, f"prev/{tag}_{k}_{y}.json", timeout=120, wait=3))["hourly"]
            except Exception as x: print(k, y, repr(x)[:100], flush=True); continue
            d = pd.DataFrame(j); d.index = pd.to_datetime(d.pop("time")); r = d.resample("D"); q = {}
            for v in vars:
                c = [x for x in d if x.startswith(v)]
                t = r[c].agg(["max", "min"]) if v == "temperature_2m" else r[c].sum(min_count=20)
                for x in c:
                    L = int(x[-1]); q[("tm" if v == "temperature_2m" else "pr", L)] = (t[x]["max"] + t[x]["min"]) / 2 if v == "temperature_2m" else t[x]
            f = pd.DataFrame(q); f.columns = [f"{a}{b}" for a, b in f.columns]; f["loc"] = k; o.append(f)
        print(k, len(o[-1]), int(o[-1].isna().sum().sum()), flush=True)
    d = pd.concat(o).astype({c: "float32" for c in o[0] if c != "loc"}); d.to_parquet(net.D / f"prev_{tag}.parquet"); print(d.shape)
if "gas" in sys.argv: grab(GAS, ["temperature_2m"], "gas")
if "crop" in sys.argv: grab(CROP, ["temperature_2m", "precipitation"], "crop")
