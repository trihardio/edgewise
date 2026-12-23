"""Real attention against another name's attention, each part and the joined book (random joins of the draws)."""
from joint import *; import sys; NEW = len(sys.argv) > 1
L = {m: pd.concat([pd.read_parquet(f) for f in sorted((ME / "data").glob("luck2_1*.parquet" if m == "idx" and NEW else f"luck_{m}_1*.parquet"))], axis=1) for m in ("idx", "coin", "us")}; X = {m: rd(f"luck_{m}_x") for m in L}; X["idx"] = X["idx"].assign(real=rd("luck2_0")["sNone"].reindex(X["idx"].index)) if NEW else X["idx"]; F0 = {"idx": 2019, "coin": 2022, "us": 2019}
own = lambda x, y0: (x[str(y0):].dropna(), {y: x.dropna() for y in range(2019, 2027)}); J = lambda d: join({m: own(s, F0[m]) for m, s in d.items()}, vol_own=False)[0]
sr = lambda x: (st(x["2019-04":], 261)["sr"], st(x["2019-04":], 261)["cagr"])
for m in L:
    a = np.array([sr(L[m][c]) for c in L[m]]); r, n = sr(X[m].real), sr(X[m].none); print(f"{m}: draws {len(a)} real sr {r[0]:.2f} cagr {r[1]:.1f} | no attention {n[0]:.2f} {n[1]:.1f} | shuffled sr mean {a[:, 0].mean():.2f} sd {a[:, 0].std():.2f}, cagr mean {a[:, 1].mean():.1f}, 95th {np.percentile(a[:, 1], 95):.1f} | real beats {np.mean(a[:, 0] < r[0]):.0%} on Sharpe, {np.mean(a[:, 1] < r[1]):.0%} on return")
rng = np.random.default_rng(0); q = np.array([sr(J({m: L[m][rng.choice(L[m].columns)] for m in L})) for _ in range(300)]); r, n = sr(J({m: X[m].real for m in X})), sr(J({m: X[m].none for m in X}))
print(f"joined: real {r[0]:.2f} {r[1]:.1f} | no attention {n[0]:.2f} {n[1]:.1f} | shuffled sr {q[:, 0].mean():.2f} sd {q[:, 0].std():.2f}, cagr {q[:, 1].mean():.1f}, 5-95% {np.percentile(q[:, 1], 5):.1f}..{np.percentile(q[:, 1], 95):.1f} | real beats {np.mean(q[:, 0] < r[0]):.0%} on Sharpe, {np.mean(q[:, 1] < r[1]):.0%} on return")
