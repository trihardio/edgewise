"""lean_all on paper: the half-yearly choice of the trade band, the check against the reviewer's weights and account, and the test's fixture.
Run from the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_lean_all.py
July 2027: add the new days to the panel first (data/cache/lean_okx/ratios.parquet has every value as first read), run the reviewer's p1_panel.py
and e1_lean.py again, then this with the new date in POINTS."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round22/review_coin_books_2")]
import lib as v

from lemma.forwardtest import lean_all as la

POINTS = ("2026-07-01", "2027-01-01")
KEYS = ("ttp", "tta", "ls")
Z = np.load(v.H / "data/w.npz")
his = {q: Z[q].astype(float) for q in "BGO"}
W = v.ban(sum(his.values()) / 3, Z["bad"])

# the choice: his roll_band, with 1 January 2027 added. X: the account's daily returns with each band
_, _, X = v.roll_band(W)
bands = {}
for p in POINTS:
    x = X[X.index < pd.Timestamp(p) - pd.Timedelta(days=1)]
    s = x.mean() / x.std() * 365**.5
    bands[p] = float(s.idxmax())
    print("band", p, bands[p], "days to", x.index[-1].date(), s.round(2).to_dict())
path = ROOT / "config/round22/lean_all.json"
path.write_text(json.dumps(json.loads(path.read_text(encoding="utf-8")) | {"bands": bands}, indent=2) + "\n", encoding="utf-8")

# parity: his panel's row t is the value of day t-1, so mine are shifted the same way
s0 = v.days.get_loc(pd.Timestamp("2023-10-15"))
val = lambda ex, a, b: {k: pd.DataFrame(v.Z[f"{ex}_{k}"].astype("float64")).shift(1).iloc[a:b].reset_index(drop=True) for k in KEYS}
mine = la.weights([val(e, s0, None) for e in "BGO"], v.M[s0:], v.CAN[s0:])
gap = np.abs(mine - sum(his.values())[s0:] / 3).sum(1)
print("my weights less his, share of the account by day: largest", gap.max(), "after the first 60 days", gap[60:].max(), "last day that differs", v.days[s0 + np.flatnonzero(gap > 1e-9)[-1]].date())
a = v.n - 121
print("started 120 days before: last 5 days", np.abs(la.weights([val(e, a, None) for e in "BGO"], v.M[a:], v.CAN[a:]) - mine[-121:]).sum(1)[-6:-1].round(4))

# fixture: 40 days of his inputs, his own weights on them, his ban step and his account
a = int(np.searchsorted(v.days, pd.Timestamp("2026-10-20")))
b = a + 40
c = np.flatnonzero(v.M[a:b].any(0))
part = {e: {k: x.iloc[:, c].astype("float32") for k, x in val(e, a, b).items()} for e in "BGO"}
v.M, v.CAN, v.n, v.k = v.M[a:b][:, c], v.CAN[a:b][:, c], b - a, len(c)
v.val = lambda key, late=0: np.log(part[key[0]][key[2:]].astype("float64"))
got = sum(v.all243(v.facts(e)) for e in "BGO") / 3
bad = Z["bad"][a:b][:, c]
banned = v.ban(got, bad)
v.days, v.COST = v.days[a:b], v.COST[c]
r, f = v.R1[a:b][:, c], v.F[a:b][:, c]
ret, turn, _, _ = v.account(banned, .001, r=r, f=f, can=v.CAN, detail=True)
out = ROOT / "tests/fixtures/round22/lean_all.npz"
np.savez_compressed(out, coins=np.array([v.C[i] for i in c]), member=v.M, can=v.CAN, days=[10, 25, 39], weights=got[[10, 25, 39]].astype("float32"),
                    bad=bad, banned=banned.astype("float32"), move=r.astype("float32"), fund=f.astype("float32"), ret=ret.to_numpy(), turn=turn.to_numpy(),
                    **{f"{e}_{k}": x.to_numpy() for e in "BGO" for k, x in part[e].items()})
print("fixture", out.stat().st_size, "bytes", len(c), "coins", "return of the 39 days", round(100 * float((1 + ret).prod() - 1), 2))
