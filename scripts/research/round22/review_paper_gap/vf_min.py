"""Own fetch of the 1-minute bars around every Venue Fade entry (Binance futures public candles), one small request each."""
import json, time, urllib.request, pandas as pd
from vf_build import D
E = pd.read_parquet(D / "vf_events.parquet"); E = E[E.t >= "2021-06-01"]; out = []; bad = []
for r in E.itertuples():
    s = int(r.t.timestamp() * 1000); u = f"https://fapi.binance.com/fapi/v1/klines?symbol={r.sym}&interval=1m&startTime={s}&limit=61"
    try:
        k = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=20))
        if not k or k[0][0] != s: bad.append(r.sym); continue
        out += [(r.Index, i, *map(float, b[1:5]), float(b[7])) for i, b in enumerate(k)]
    except Exception as e: bad.append(f"{r.sym}:{e}")
    time.sleep(.15)
pd.DataFrame(out, columns="k m open high low close qv".split()).to_parquet(D / "vf_min.parquet"); print(len(E), "events", len(set(o[0] for o in out)), "fetched; failed", len(bad), bad[:12])
