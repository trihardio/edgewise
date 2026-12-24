"""Headline rebuild: 522 versions, yearly choice of five, against the lab's file."""
from engine import *
import pandas as pd
p = load(); t = time.time(); d = p["days"]; T = len(d); print("panel", d[0], d[-1], p["C"].shape)
R, info = run(p, quiet=False); np.savez(D / "data/grid.npz", R=R, info=np.array(info, dtype=object).astype(str)); print(len(info), "versions", round(time.time() - t), "s")
q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1; k, r, pick = chain(R, d); qk = q[-len(k):]
print("mine", stat(k, r)); print("QQQ ", stat(k, qk)); print("alpha a year, t, beta", alpha(r, qk))
for Y, L in pick.items(): print(Y, [":".join(map(str, info[i][:6])) for i in L])
L = pd.read_csv(D.parent / "ndx_rotation/returns_strongest_few.csv", parse_dates=[0]); L.columns = ["date", "ret"]; L = L.set_index("date").ret
m = pd.Series(r, k.astype("datetime64[ns]")); j = pd.concat([m, L], axis=1, keys=["m", "l"]).dropna(); print("lab file", L.index[0].date(), L.index[-1].date(), len(L), "common", len(j), "corr", round(j.corr().iloc[0, 1], 4))
print("lab ", stat(j.index.values.astype("datetime64[D]"), j.l.values)); m.rename("ret").rename_axis("date").to_csv(D / "returns_mine.csv")
for N in NS: b = [i for i, x in enumerate(info) if x[1] == N]; s = [stat(k, R[i][-len(k):]) for i in b]; print("N", N, "median cagr", np.median([x["cagr"] for x in s]), "sharpe", np.median([x["sharpe"] for x in s]), "share beating QQQ sharpe", round(np.mean([x["sharpe"] > stat(k, qk)["sharpe"] for x in s]), 2))
