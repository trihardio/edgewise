"""Does forwardtest/unlock_short.py give the reviewer's weights? Every coin-day 2022 to November 2026, and the test's fixture."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path[:0] = [str(HERE.parent / "review_shorts"), str(ROOT / "src")]
import unl

from edgewise.forwardtest import unlock_short as u

r, w, _ = unl.run(detail=True)
S = unl.S
day = lambda i: (i - pd.Timestamp("1970-01-01", tz="UTC")).days
held, rule = unl.idx, u.CONFIG["2027"]
files = {k: {"start": int(S.index[0]), "seen": unl.pub.get(k, 10**9), "s": S[k].tolist()} for k in S}
jump = pd.DataFrame({k: [u.jumps(f, day(d), rule["days"])[-1] for d in held] for k, f in files.items()}, held)
first = {}
for k in S.columns:
    first[k] = unl.c[k].first_valid_index()
    p = ROOT / "data/cache/binance_vision/spot_1h" / (k.split(":")[1] + ".parquet")
    if p.exists():
        sp = pd.read_parquet(p, columns=["close"]).index[0]
        first[k] = min(first[k], (sp if sp.tz else sp.tz_localize("UTC")).floor("D"))
bars = [x[S.columns] for x in (unl.hi, unl.lo, unl.c, unl.q)]
mine = u.shorts(*bars, jump, pd.Series(first), rule)
a, b = mine["2022":], w["2022":]
d = (a - b).abs()
print("coin-days", int((b > 0).sum().sum()), "held by the module", int((a > 0).sum().sum()), "largest difference", float(d.max().max()))
print(d.stack()[lambda x: x > 1e-9].head(12))
keep = ["binance:GUNUSDT", "binance:MEUSDT", "binance:MONUSDT", "binance:LAYERUSDT", "binance:BTCUSDT"]
keep = [k for k in keep if k in S and (b[k] > 0).any()]
i = pd.date_range("2026-01-01", "2026-06-30", tz="UTC")
cols = {n: x[keep].reindex(i) for n, x in zip(("high", "low", "close", "qv"), bars, strict=True)} | {"want": w[keep].reindex(i)}
out = ROOT / "tests/fixtures/round19"
out.mkdir(parents=True, exist_ok=True)
pd.concat(cols, axis=1).to_parquet(out / "unlock_short.parquet")
lo, hi = day(i[0]), day(i[-1]) + 40
json.dump({k: {"seen": unl.pub[k], "first": str(first[k].date()), "start": lo, "s": S[k].reindex(range(lo, hi)).round(4).tolist()} for k in keep},
          open(out / "unlock_short.json", "w"))
print(keep, (cols["want"] > 0).sum().to_dict(), np.round((out / "unlock_short.parquet").stat().st_size / 1e3), "KB")
