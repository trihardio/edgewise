"""What each switch adds to the six books of round 22's portfolio lab at the same bad-case fall (its own rules: mix22.py), crypto at 1x, and with the book's old and new form as a seventh book."""
import sys
from common import *
PO = RES / "round22/portfolio"; sys.path.insert(0, str(PO)); 
import mix22 as X
R, R2 = (pd.read_parquet(PO / f"data/{k}.parquet") for k in ("R", "R2")); L_ = "../round23/all_versions/returns_"
print("in the table already:", [n for n in X.OLD if any(k in n for k in ("carry", "unlock", "flow", "miner", "mine"))], {n: X.CRASH.get(n) for n in ("unlock", "miner", "flow1", "carry", "scarry")})
PAIR = {"unlock": ("unlock_short_live", "unlock_short_five", 1.2, 6.9, 13.7, .05), "flowm": ("flow_machine_live", "flow_machine_two_layers", 1.1, 25.2, 28.7, .27), "miner": ("miner_all_live", "miner_all_three_bands", 1.1, 12.5, 14.9, .27), "carry": ("small_coin_carry_live", "small_coin_carry_five", 1., 12.6, 14.0, .05)}
for k, (a, b, g, xa, xb, cr) in PAIR.items():
    for t, f, x2 in (("_live", a, xa), ("_avg", b, xb)):
        n = k + t; X.ALL[n] = (L_ + f + ".csv", "cr", g, .5, x2, 0, None, "USD", "now"); X.NAMES.append(n); X.PL[n] = "cr"; X.G[n] = g; X.WHEN[n] = "now"; X.CRASH[n] = cr
        s = X.day(pd.read_csv(next(p for p in (H / f"data/extra/returns_{f}.csv", H / f"returns_{f}.csv") if p.exists()))); R[n] = s.reindex(R.index); gg = np.log1p(s).mean() * 365; R2[n] = (s - max(0, gg - np.log1p(x2 / 100)) / 365).reindex(R.index)
NM = X.N6 + [k + t for k in PAIR for t in ("_live", "_avg")]; T = X.plan(R); T["x2"] = (np.log1p(R.loc[:X.END, T.index]).mean() - np.log1p(R2.loc[:X.END, T.index]).mean()) * 365; D = X.dense(R, NM)
W = R["2021":X.END].rolling(5).sum().iloc[::5]; print(W[NM].corr(min_periods=40)[X.N6].iloc[6:].round(2).to_string())
print((T.loc[NM, ["mean", "vol", "plan"]] * 100).round(1).to_string())
for f in (1., 2.):
    b = X.row(R, R2, D, T, "six of round 22", X.N6, fc=f); print("crypto at", f, {k: round(float(b[k]), 1) for k in ("yr", "sr", "dd", "plan", "bad")}, flush=True)
    for k in PAIR:
        q = {t: X.row(R, R2, D, T, k + t, X.N6 + [k + t], fc=f) for t in ("_live", "_avg")}
        for t, r in q.items(): print(f"   + {k + t:12s} plan {r['plan']:.1f} bad {r['bad']:.1f} added at the same bad-case fall {X.added(r, b):+.2f}  history {r['yr']:.1f} / {r['sr']:.2f} / {r['dd']:.1f}", flush=True)
        print("      averaged against live inside the account:", {a: (round(float(v), 2) if np.isscalar(v) else v) for a, v in X.gain(q["_avg"]["x"], q["_live"]["x"]).items()}, flush=True)
