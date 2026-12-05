"""Mechanics: share of NaN/<=0 rows by quarter (full cache) and coins with metrics files before 2021-12 (no returns)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import lib
acc, early = [], {}
for d in sorted(lib.MCACHE.iterdir()):
    files = sorted(f.stem for f in d.glob("*.parquet") if f.stem < "2021-12-01")
    if files:
        early[d.name] = [files[0], len(files)]
    m = lib.metrics(d.name)
    if m is None:
        continue
    q = m.index.tz_localize(None).to_period("Q").astype(str)
    for c, k in (("sum_toptrader_long_short_ratio", "W"), ("count_long_short_ratio", "A"), ("sum_open_interest", "OI")):
        acc.append(pd.DataFrame({"q": q, "k": k, "bad": (m[c].isna() | (m[c] <= 0)).to_numpy()}))
A = pd.concat(acc).groupby(["q", "k"])["bad"].mean().unstack().round(3)
print(A.to_string())
print("coins with files before 2021-12:", len(early), json.dumps(dict(list(early.items())[:12])))
(lib.OUT / "quality_quarters.json").write_text(json.dumps({"bad_share": A.to_dict(), "early": early}))
