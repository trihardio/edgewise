"""lean_okx on paper: the half-yearly choice of venues, the check against the reviewer's weights, and the test's fixture.
Run from the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round21/wire_lean_okx.py
July 2027: add the new days to the panel and to OKX's files first (data/cache/lean_okx/ratios.parquet has every value as first read),
run review_more_venues/v1_lean.py again, then this with the new date in POINTS."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round21/review_more_venues")]
import v1_lean as v

from lemma.forwardtest import lean_okx as lo

POINTS = ("2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01", "2027-01-01")
KEYS = ("ttp", "tta", "ls")
D = v.H / "data"
R = pd.read_parquet(D / "R.parquet")
rf, W = np.load(D / "rf.npz"), np.load(D / "w.npz")
r, f, can, L = rf["r"], rf["f"], rf["can"], rf["L"]
R = R.loc[:"2026-12-21"]

# the choice: his chain(), with 1 January 2027 added
SETS = ["B", "G", "BG", "B.okx", "G.okx", "BG.okx", "GX", "BGX", "BX"]
for p in POINTS:
    x = R.loc["2024-04-01":pd.Timestamp(p) - pd.Timedelta(days=2), SETS]
    s = (x.mean() / x.std() * 365**.5).sort_values(ascending=False)
    print("choice", p, s.head(3).round(2).to_dict())

ML = v.M & L
gate = {k: pd.DataFrame(v.Z[f"G_{k}"].astype("float64")) for k in KEYS}
okx = {k: pd.DataFrame(x) for k, x in v.okx_shift(v.raw_okx(), pd.Timestamp("2026-08-07")).items()}
sets = {"G.okx": [gate], "GX": [gate, okx]}
i = v.i0
cut = lambda venue, a: {k: x.iloc[a:].reset_index(drop=True) for k, x in venue.items()}

for k, ss in sets.items():
    gap = np.abs(lo.weights([cut(s, i) for s in ss], ML[i:], can[i:]) - W[k][i:]).sum(1)
    print(k, "my weights less his from March 2024: days that differ", [str(v.days[i + t].date()) for t in np.flatnonzero(gap > 1e-5)][-3:],
          "largest after them", gap[gap <= 1e-5].max())
a = len(v.days) - 121
short = lo.weights([cut(gate, a)], ML[a:], can[a:])
print("started 120 days before: share of the account that differs on the last 5 days", np.abs(short - W["G.okx"][a:]).sum(1)[-6:-1].round(4))

# without the two stock tickers that OKX's list shares with coins
no = ML.copy()
no[:, [v.C.index("ONUSDT"), v.C.index("QNTUSDT")]] = False
print("his book        ", v.stat(R.loc["2025":, "G.okx"]))
print("without ON, QNT ", v.stat(v.pnl(np.vstack([np.zeros((i, len(v.C))), lo.weights([cut(gate, i)], no[i:], can[i:])]), r, f)[0].loc["2025":"2026-12-21"]))

# fixture: 40 days of his inputs and his own function's weights on them
a = int(np.searchsorted(v.days, pd.Timestamp("2026-10-20")))
b = a + 40
c = np.flatnonzero(ML[a:b].any(0))
part = lambda venue: {k: x.iloc[a:b, c].astype("float32").reset_index(drop=True) for k, x in venue.items()}
v.i0 = 0
his = {k: v.weights([{q: x.to_numpy("float64") for q, x in part(s).items()} for s in ss], ML[a:b][:, c], can[a:b][:, c]) for k, ss in sets.items()}
out = ROOT / "tests/fixtures/round21/lean_okx.npz"
np.savez_compressed(out, mask=ML[a:b][:, c], can=can[a:b][:, c], G=his["G.okx"][[10, 25, 39]], GX=his["GX"][[10, 25, 39]],
                    **{f"{n}_{k}": x.to_numpy() for n, s in (("gate", gate), ("okx", okx)) for k, x in part(s).items()})
print("fixture", out.stat().st_size, "bytes", json.dumps({"coins": len(c)}))
