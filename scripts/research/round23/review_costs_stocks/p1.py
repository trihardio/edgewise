"""My own quick check of what each change adds to the six books: fixed money shares (crypto 35, IDX 26, US 39, halves inside), daily, 2022 to 2026. Not the planner."""
import acct as A, numpy as np, pandas as pd
from v1 import acct, X, ME, yr, i0, T, days
import n1, f3, pickle
R, R2 = (pd.read_parquet(ME.parents[1] / f"round22/portfolio/data/{k}.parquet") for k in ("R", "R2")); S = dict(flowc=.175, lean_two=.175, vote_new1=.13, three_new=.13, engineA=.195, fresh_d=.195)
def ser(d, r): s = pd.Series(np.asarray(r), pd.DatetimeIndex(d)); return s.reindex(R.index).fillna(0)
f = np.load(ME / "data/f3.npz"); z = np.load(ME / "data/f2.npz"); us = f3.days; cor = pd.read_csv(ME / "returns_corrected_filing_drift_blend.csv", parse_dates=["date"]).set_index("date")["ret"]
for cx, B in ((1, R), (2, R2)):
    W = np.load(ME / f"data/Wv_refit_{cx}.npy"); v0, v1 = acct(W, .01, 0, cx=float(cx))["ret"], acct(W, .025, 1, cx=float(cx))["ret"]; P1, P6 = (np.load(ME / f"data/N{k}_refit_{cx}.npy") for k in (1, 6)); t0 = n1.acc(P1, .02, 0, cx=float(cx))["ret"]; t1 = np.load(ME / f"data/n6chain_{cx}.npy")
    dl = {"vote_new1": ser(days, v1) - ser(days, v0), "three_new": ser(days, t1) - ser(days, t0), "fresh_d": ser(us, f[f"blend|{cx}|claim"]) - ser(us, z[f"blend|{cx}|live"])}; dt = ser(us, f[f"blend|{cx}|twm"]) - ser(us, z[f"blend|{cx}|live"])
    b = B.loc["2022-01-01":"2026-12-21", list(S)].fillna(0); w = pd.Series(S); m0 = (b * w).sum(1); an = 365 ** .5
    def rep(n, x): x = x.loc[m0.index]; k = m0.std() / x.std(); g = x * k - m0; mo = g.groupby(g.index.to_period("M")).sum(); print(f"x{cx} {n:28s} a year {100*((1+x).prod()**(365/len(x))-1):.1f} Sh {x.mean()/x.std()*an:.2f} gain at equal swings {100*g.mean()*365:+.1f} (monthly t {mo.mean()/mo.std()*len(mo)**.5:.1f})")
    rep("as it runs", m0)
    for n, d in dl.items(): rep(n, m0 + S[n] * d.loc[m0.index])
    rep("TWM only", m0 + S["fresh_d"] * dt.loc[m0.index]); rep("all three as claimed", m0 + sum(S[n] * d.loc[m0.index] for n, d in dl.items()))
