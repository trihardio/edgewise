"""Task 1 bar sanity on the extension: overlap with the shared cache, flat bars, zero volume, zero opens, gaps."""
import json

import numpy as np
import pandas as pd

import bc

res = {}
for kind, cache, step in (("spot_1d", "spot_1d", "1D"), ("spot_1h", "spot_1h", "1h"), ("perp_1h", "perp_1h", "1h"),
                          ("funding", "funding", None)):
    st = {"files": 0, "rows": 0, "overlap_rows": 0, "overlap_mismatch": 0, "flat": 0, "zero_vol": 0, "zero_open": 0,
          "gaps": 0, "gap_examples": [], "mismatch_examples": []}
    for f in sorted((bc.EXT / kind).glob("*.parquet")):
        e = pd.read_parquet(f)
        st["files"] += 1
        st["rows"] += len(e)
        c = bc.BV / cache / f.name
        if kind == "funding" and not c.exists():
            c = bc.BV / "funding_archive" / f.name
        if c.exists():
            a = pd.read_parquet(c)
            a.index = pd.DatetimeIndex(a.index).floor("s")
            e2 = e.copy()
            e2.index = pd.DatetimeIndex(e2.index).floor("s")
            ix = a.index.intersection(e2.index)
            cols = ["rate"] if kind == "funding" else ["open", "high", "low", "close"]
            if len(ix):
                x, y = a.loc[ix, cols].to_numpy(float), e2.loc[ix, cols].to_numpy(float)
                bad = ~np.isclose(x, y, rtol=1e-9, atol=1e-12)
                st["overlap_rows"] += len(ix)
                n = int(bad.any(axis=1).sum())
                st["overlap_mismatch"] += n
                if n and len(st["mismatch_examples"]) < 5:
                    st["mismatch_examples"].append(f.stem)
        if kind != "funding":
            st["flat"] += int((e["high"] == e["low"]).sum())
            st["zero_vol"] += int((e["volume"] == 0).sum())
            st["zero_open"] += int((e["open"] <= 0).sum())
            d = e.index.to_series().diff().dropna()
            g = int((d > pd.Timedelta(step)).sum())
            st["gaps"] += g
            if g and len(st["gap_examples"]) < 5:
                st["gap_examples"].append(f.stem)
    res[kind] = st
# the new pairs (full history): sanity by year
yr = {}
for s in json.loads((bc.OUT / "new_spot_pairs.json").read_text()):
    f = bc.EXT / "spot_1d" / f"{s}.parquet"
    if f.exists():
        e = pd.read_parquet(f)
        for y, g in e.groupby(e.index.year):
            r = yr.setdefault(int(y), [0, 0, 0, 0])
            r[0] += len(g); r[1] += int((g.high == g.low).sum()); r[2] += int((g.volume == 0).sum()); r[3] += int((g.open <= 0).sum())
res["new_pairs_by_year(rows,flat,zero_vol,zero_open)"] = yr
(bc.OUT / "sanity.json").write_text(json.dumps(res, indent=1))
for k, v in res.items():
    print(k, v if not isinstance(v, dict) or "files" not in v else {kk: vv for kk, vv in v.items()})
