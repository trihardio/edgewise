"""The lab's own family weights (west3.pkl) through my scaler and simulator: does their file come back, and what do their weights give in funds, without goods, without the best three."""
import numpy as np, pandas as pd
from w_mix import *; from sim import *; from w_full import FUND
CURVE = ("all carry", "group carry", "all front against next", "group front against next", "own carry", "own both")
def line(t, z): s, yy = stats(z); print(f"{t:36s}", {k: float(v) for k, v in s.items()}, era_line(z), flush=True)
w, BL, rl, cl = pd.read_pickle(LAB / "data/west3.pkl"); rl = rl.astype(float); print("families", list(BL), "last day", rl.index[-1].date()); rl = rl["1986":]
r, *_ = full(); print("their returns against mine, daily correlation after March 2024", {c: round(float(rl[c]["2024-04":].corr(r[c]["2024-04":])), 2) for c in N if r[c]["2024-04":].notna().any()})
B = {g: b.astype(float).reindex(rl.index).fillna(0)[N] for g, b in BL.items()}; c, ro = era(rl.index); R = rl[N]
def comb(names): on = sum((B[a].abs().sum(axis=1).rolling(20, min_periods=1).max() > 0).astype(float) for a in names).replace(0, np.nan); return scale(sum(B[a] for a in names).div(on, axis=0).fillna(0), R)
nc = [g for g in B if g not in CURVE]; X = comb(nc); f = lambda X, R=R, **k: run(X, R, c[R.columns], ro[R.columns], **k); S0 = "1995-01-05"
y = f(X)[0][S0:]; line("lab weights, my simulator", y); L = pd.read_csv(LAB / "returns_west_mix_no_curve.csv", index_col=0, parse_dates=True).ret; print("corr with lab file", round(pd.concat([y, L], axis=1).dropna().corr().iloc[0, 1], 3)); line("  since 2010", y["2010":]); line("  2x", f(X, k=2.)[0][S0:])
line("lab weights on MY prices", run(X.reindex(r.index).ffill(), r, *era(r.index))[0][S0:]); g = [a for a in nc if "stock" in a]; line("no curve, without goods", f(comb([a for a in nc if a not in g]))[0][S0:])
P = f(X)[2]; G = (P.shift() * R.fillna(0))[S0:].sum().sort_values(); top = list(G.index[-3:]); line("no curve, without " + ",".join(top), f(X.drop(columns=top), R.drop(columns=top))[0][S0:])
F = pd.read_parquet(LAB / "data/funds.parquet"); q = F[[k for k in F if k.endswith("|Close")]].rename(columns=lambda k: k.split("|")[0]); q = q[(q.index >= "2011-06-01") & (q.index.day_of_week < 5)]; ix = q.index[q.GLD.notna()]; bill = q.BIL.reindex(ix).ffill().pct_change()
fr = pd.DataFrame({k: q[t].reindex(ix).ffill().pct_change(fill_method=None) - bill for k, t in {**FUND, "COPPER": "COPA.L"}.items()}); fr = fr.mask(fr.abs() > .4); Xf = X[list(fr)].reindex(ix).ffill().where(fr.notna(), 0); Xs = scale(Xf, fr); c5 = pd.DataFrame(5e-4, ix, fr.columns)
z, _, Pf = run(Xs, fr, c5, c5 * 0); sh = Pf.clip(upper=0).abs().sum(axis=1).shift().fillna(0); line("no curve in 17 funds, 5 bp, free borrow", z["2012":])
for b in (1, 3): line(f"  borrow {b}% a year", (z - sh * b / 25200)["2012":])
(z - sh / 25200)["2012":].rename("ret").rename_axis("date").to_csv(H / "returns_mix_no_curve_17_funds.csv"); line("  futures, same days", y["2012":]); line("  hold the 17 funds, equal risk", run(scale(weights(fr.notna().astype(float), fr), fr), fr, c5, c5 * 0)[0]["2012":])
