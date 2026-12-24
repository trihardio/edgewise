"""The books' own scores for every coin and day, in one shape. Row d is known at the close of UTC day d (values of the
top-trader ratios close then too); a pick made from it fills at 04:00 UTC of d + 1, as Big Money Lean does.

data/scores.npz: days (2020-01-01 .. 2026-12-21), keys, and day x coin float32 arrays
  flow      today's Flow Book v2 score: the seven sums of groups, ranked inside the 40, 80 and 150 most traded, averaged (-0.5 .. 0.5)
  floww     the weight Flow Book v2 (without its trend part) wants to hold that day, times 30-day volatility (undoes the inverse-volatility size)
  lean      Big Money Lean: rank of (lean + size) averaged over 1, 3 and 7 days on Binance and Gate (-0.5 .. 0.5)
  pick      Winner Picker: chance of +30% minus chance of -30% in 14 days (quarterly refit); up30 and mean are its other two outputs
  mlb       ML Book weight
  fund7     mean daily funding of the last 7 days
  tk, oi, ls  the parts of flow: taker, buying against open interest, crowd
  rank, mqv, age, vol30, has_ls  size, liquidity, age, volatility, "has a long/short value"
  ban_b, ban_u  dear to borrow (over 100% a year on one of the last 3 days), unlock over 5% of supply in 30 days
"""
import os
import re
import sys
from pathlib import Path

os.environ["DEC"] = "1"
sys.dont_write_bytecode = True
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
RS = H.parents[1]
keys = pd.read_parquet(H / "data/coins.parquet").key.tolist()
days = pd.date_range("2020-01-01", "2026-12-21")
OUT = {}


def put(name, a, d, cols, venue="binance:"):
    x = pd.DataFrame(np.asarray(a, dtype="float32"), index=pd.DatetimeIndex(d).tz_localize(None), columns=[venue + str(c) for c in cols])
    OUT[name] = x.loc[:, ~x.columns.duplicated()].reindex(index=days, columns=keys).to_numpy("float32")
    v = OUT[name]
    print(f"{name:8s} filled {np.isfinite(v).mean():.3f}  coins a day by year", {y: int(np.isfinite(v[days.year == y]).sum(1).mean()) for y in range(2020, 2027)}, flush=True)


# ── flow ──
sys.path.insert(0, str(RS / "round19/review_flowbook"))
import rv

tot, n, parts = 0, 0, {}
wt = {40: .5 / 3 + 1 / 9, 80: 1 / 6 + 1 / 9 + 1 / 3, 150: 1 / 9}  # how often each slice is used in the live grid
num, den = 0, 0
for t, w in wt.items():
    g = rv.groups(rv.uni(t))
    s = 0
    for st in rv.SETS:
        x = sum(g[a].fillna(0) for a in st).where(g[st[0]].notna())
        s = s + (x.rank(axis=1, pct=True) - .5).fillna(0) / len(rv.SETS)
    s = s.where(rv.uni(t))
    num, den = num + s.fillna(0) * w, den + s.notna() * w
    if t == 150:
        parts = g
put("flow", (num / den.where(den > 0)).to_numpy(), rv.idx, rv.cols)
for a, b in (("tk", "flowM"), ("oi", "flowOI"), ("ls", "crowd"), ("carry", "carryM")):
    put(a, parts[b].to_numpy(), rv.idx, rv.cols)
fw = pd.read_parquet(RS / "round21/vetoes/data/flow_only_w.parquet").reindex(index=rv.idx, columns=rv.cols)
put("floww", (fw * rv.vol.clip(lower=.01)).where(rv.uni(150)).to_numpy(), rv.idx, rv.cols)
put("fund7", rv.P["fsig"].rolling(7, min_periods=3).mean().to_numpy(), rv.idx, rv.cols)
put("rank", rv.RK.to_numpy(), rv.idx, rv.cols)
put("mqv", rv.med.to_numpy(), rv.idx, rv.cols)
put("age", rv.age.to_numpy(), rv.idx, rv.cols)
put("vol30", rv.vol.to_numpy(), rv.idx, rv.cols)
put("has_ls", np.where(rv.uni(150), rv.P["ls"].notna(), np.nan), rv.idx, rv.cols)
# ── lean ──
sys.path.insert(0, str(RS / "round20/review_insider_crypto"))
import r2_lean as r2

M = r2.M
f = [r2.facts(ex, M) for ex in ("B", "G")] if "B_ttp" in r2.Z.files else None
if f is None:
    print("lean panel fields", r2.Z.files)
    sys.exit(1)
x = sum(f[0][("both", k)] + f[1][("both", k)] for k in (1, 3, 7))
put("lean", (pd.DataFrame(x).rank(axis=1, pct=True) - .5).to_numpy(), r2.days, r2.C)
x = sum(f[0][("both", k)] for k in (1, 3, 7))
put("leanb", (pd.DataFrame(x).rank(axis=1, pct=True) - .5).to_numpy(), r2.days, r2.C)
# ── picker and ML book ──
Z = np.load(RS / "round19/review_ml_crypto/data/scores.npz")
C = pd.read_parquet(RS / "round19/review_ml_crypto/data/ext/close.parquet" if (RS / "round19/review_ml_crypto/data/ext/close.parquet").exists() else RS / "round19/review_flowbook/data/close.parquet")
print("picker arrays", {k: Z[k].shape for k in Z.files}, C.shape)
cd = pd.date_range("2020-01-01", periods=Z["all_updn"].shape[0])
for a, b in (("pick", "all_updn"), ("up30", "all_up30"), ("pmean", "all_mean")):
    put(a, Z[b], cd, C.columns)
F = np.load(RS / "round19/review_ml_crypto/data/F_average.npy").astype("float32")
F = np.vstack([F[1:], np.full((1, F.shape[1]), np.nan, "float32")])  # row t was held on day t, so it was decided at the close of t - 1
put("mlb", np.where(np.abs(F) > 0, F, np.nan), pd.date_range("2020-01-01", periods=len(F)), C.columns)
# ── do not hold ──
K = pd.read_pickle(RS / "round21/review_vetoes/data/flags.pkl")
bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z])", "", s.split(":")[-1].removesuffix("USDT"))
for name, X in (("ban_b", (K["B"] > 1.).astype(float).rolling(3, min_periods=1).max() > 0), ("ban_u", (K["A30"] > .05) & K["known"])):
    o = {}
    for c in X.columns:
        o.setdefault(bare(str(c)), X[c].fillna(False).astype("float32"))
    y = pd.DataFrame({k: o[bare(k)] for k in keys if bare(k) in o})
    y.index = pd.DatetimeIndex(y.index).tz_localize(None)
    OUT[name] = y.reindex(index=days, columns=keys).to_numpy("float32")
    v = OUT[name]
    print(name, "flagged coins a day", {yr: round(float(np.nansum(v[days.year == yr]) / (days.year == yr).sum()), 1) for yr in range(2022, 2027)})
np.savez(H / "data/scores.tmp.npz", days=days.to_numpy(), keys=np.array(keys), **OUT)
(H / "data/scores.tmp.npz").rename(H / "data/scores.npz")
