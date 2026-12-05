"""Prove holdout_lib.run reproduces the design table before the one look: end = 2024-07-01 (design data only, no REST
top-up). Run A: every decision (must equal design_results.json exactly). Run B: decisions from 2023-07-01 on (exercises
the first-decision-day path the look uses; compared with the design trades whose signal day is on or after it).

  .venv/bin/python -I scripts/research/round8/listing-coverage/window_check.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
import holdout_lib as H  # noqa: E402
import pandas as pd  # noqa: E402

out = C.OUT / "window_check"
a = H.run(C.CUT, None, out / "all", top_up=False)
d = json.loads((C.OUT / "design_results.json").read_text())
print("A: equals design_results.json:", json.loads(json.dumps(a, default=str)) == d)
d0 = pd.Timestamp("2023-07-01", tz="UTC")
b = H.run(C.CUT, d0, out / "from_2023-07", top_up=False)
for g in b:
    t = pd.read_csv(C.OUT / f"trades_{g}.csv", parse_dates=["entry"])
    t = t[t.entry - pd.Timedelta("1D") >= d0]
    print(f"B: {g}: window run {b[g].get('trades')} trades, design trades with signal day >= d0: {len(t)}"
          f" | mean R {b[g].get('exp_r')} vs {round(float(t.r.mean()), 4) if len(t) else None}")
print(H.table(b).splitlines()[0][:80])
