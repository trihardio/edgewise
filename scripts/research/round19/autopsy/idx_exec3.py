"""Is the same-close gain steady? 12 versions of the leaders book, same-close fills minus next-open fills, by year, with a paired t."""
from idx_exec2 import *
rows = []
for N in (5, 10, 20):
    for tm in (2.5, 3.):
        for kq in (.8, .9):
            ss = UP & (K >= kq) & g[:, None] & (r5 < .2); R0 = {}
            for n, (B, S_) in {"open": (O, O), "close": (pc, pc), "sell": (O, pc)}.items():
                Q = dict(P); Q["OS"] = O; Q["O"] = B; Q["SX"] = S_
                R0[n] = sim2(Q, F, ss, a, b, key=K, N=N, eq_w=True, wmax=1 / N, T=None, entry="open", gate=g, st=5., tm=tm)[0].pct_change().fillna(0)["2015":]
            for n in ("close", "sell"):
                df = np.log1p(R0[n]) - np.log1p(R0["open"]); w = df.resample("ME").sum(); y = (df.groupby(df.index.year).sum() * 100).round(1)
                rows.append(dict(N=N, tm=tm, kq=kq, v=n, base=met(R0["open"])[0], new=met(R0[n])[0], t=w.mean() / w.std() * len(w) ** .5, yrs_up=int((y > 0).sum()), y=y.tolist()))
t = pd.DataFrame(rows).round(2); t.to_csv(H / "data/idx_exec3.csv", index=False)
print(t.drop(columns="y").to_string()); print(t.groupby("v")[["base", "new", "t"]].mean().round(2)); print(np.mean(t[t.v == "close"].y.tolist(), 0).round(1))
