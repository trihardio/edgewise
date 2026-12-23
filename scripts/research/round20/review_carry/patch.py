"""Turns dec_raw.pkl (dl1.py) into daily panels for the perps the lab stopped fetching on 30 November 2026."""
import numpy as np
import pandas as pd

O = "scripts/research/round20/review_carry/data/"
D = "scripts/research/round20/carry/data/"
raw, out = pd.read_pickle(O + "dec_raw.pkl"), {}
for (c, p), (k, f) in raw.items():
    if p == "bn":
        if not isinstance(k, list) or not k:
            print("no", c, p, str(k)[:60])
            continue
        b = pd.DataFrame(k).iloc[:, [0, 1, 2, 3, 4, 7]].astype(float)
        r = pd.Series([float(x["fundingRate"]) for x in f], pd.to_datetime([int(x["fundingTime"]) for x in f], unit="ms", utc=True))
    else:
        L = k["result"]["list"] if isinstance(k, dict) else []
        if not L:
            print("no", c, p, str(k)[:60])
            continue
        b = pd.DataFrame(L).iloc[:, [0, 1, 2, 3, 4, 6]].astype(float).sort_values(0)
        r = pd.Series([float(x["fundingRate"]) for x in f], pd.to_datetime([int(x["fundingRateTimestamp"]) for x in f], unit="ms", utc=True))
    b.columns = list("tohlcq")
    b.index = pd.to_datetime(b.t.astype("int64"), unit="ms", utc=True)
    b = b[:"2026-12-22"]
    for x in "ohcq":
        out.setdefault((p, x), {})[c] = b[x]
    d = (r.index.round("min") - pd.Timedelta(minutes=1)).floor("D")
    out.setdefault((p, "f"), {})[c] = r.groupby(d).sum()["2026-11-29":"2026-12-21"]
out = {k: pd.DataFrame(v) for k, v in out.items()}
for v in ("bn", "by"):                                        # the overlap with the lab's panel must agree
    for f in "of":
        if (v, f) in out:
            x = out[v, f]
            m = pd.read_parquet(D + f"p_{v}_{f}.parquet").reindex(x.index).reindex(columns=x.columns)
            e = ((x / m - 1) if f == "o" else (x - m)).abs().to_numpy()
            print(v, f, "overlap cells", int(np.isfinite(e).sum()), "max gap", float(np.nanmax(e)))
pd.to_pickle(out, O + "dec_patch.pkl")
print("patched", {k: x.shape for k, x in out.items()})
