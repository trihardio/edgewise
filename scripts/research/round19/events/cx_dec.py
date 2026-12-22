"""December 2026 (no earlier round has these bars for this rule): did a cascade fire, and what did it pay? 1h bars cached from the Binance API by the forward labs."""
import glob, json, pathlib, sys, re, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; ROOT = H.parents[3]; sys.path.insert(0, str(H.parents[1] / "round16/p2_data")); import panel
C, O = {}, {}
for f in glob.glob(str(ROOT / "data/cache/binance_fapi_dec2026/*_1h_*.json")):
    s = pathlib.Path(f).name.split("_1h_")[0]; j = json.load(open(f)); j = j if isinstance(j, list) else j.get("data", [])
    if not j: continue
    d = pd.DataFrame(j).iloc[:, [0, 1, 4]].astype(float); d.index = pd.to_datetime(d[0].astype("int64"), unit="ms", utc=True); C[s] = pd.concat([C[s], d.iloc[:, 2]]) if s in C else d.iloc[:, 2]; O[s] = pd.concat([O[s], d.iloc[:, 1]]) if s in O else d.iloc[:, 1]
C = pd.DataFrame({k: v[~v.index.duplicated()] for k, v in C.items()}).sort_index(); O = pd.DataFrame({k: v[~v.index.duplicated()] for k, v in O.items()}).reindex(C.index); print(C.shape, C.index[0], C.index[-1])
mem = {q: [s for e, s in panel.members("2026-11", q) if s in C] for q in ("1-40", "41-100")}; print({k: len(v) for k, v in mem.items()})
for q, ms in mem.items():
    r = C[ms].pct_change(fill_method=None).mean(axis=1).fillna(0); e = (1 + r).cumprod(); r = r[r.index >= "2026-12-01"]
    for lk, th in ((4, -.07), (4, -.09), (12, -.1), (24, -.13)):
        w = (e / e.shift(lk) - 1); w = w[w.index >= "2026-12-01"]; h = w[w <= th]; print(q, lk, th, "worst", round(w.min() * 100, 1), str(w.idxmin())[:13], "fires", [str(z)[:13] for z in h.index[:3]])
        if len(h): i = O.index.get_loc(h.index[0]) + 1; print("    then", {k: round(float((O[ms].iloc[min(i + k, len(O) - 1)] / O[ms].iloc[i] - 1).mean()) * 100, 1) for k in (12, 24, 48, 96)})
