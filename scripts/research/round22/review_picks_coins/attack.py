"""Attacks on my own rebuild: a day late, no ban list, best coins out, luck twins, market exposure, worse stop fills, other shapes, single families."""
import sys, numpy as np, pandas as pd, pick as P
Z = np.load(P.D / "Z.npy"); w = P.w; B = range(16); avg = lambda **k: pd.DataFrame({b: P.run(Z[b], **k) for b in B}).mean(axis=1)
base = pd.read_parquet(P.D / "books.parquet").mean(axis=1); s = lambda n, r: print(f"{n:28s}", P.st(r), flush=True)
s("base", base); s("no ban list", avg(ban=False))
Zl = np.roll(Z, 1, axis=1); s("a day late", pd.DataFrame({b: P.run(Zl[b]) for b in B}).mean(axis=1)); del Zl
for n in (5, 20, 40): s(f"{n} a side", avg(n=n))
for x in (.01, .03):
    keep = {k: w[k].copy() for k in "LS"}
    for k in "LS":
        i, j = np.nonzero(w[k + "K"] == 1); w[k][i, j, w[k + "D"][i, j]] -= x * w[k + "X"][i, j]
    s(f"stops filled {100 * x:.0f}% worse", avg()); w.update(keep)
keep = {k: w[k] for k in ("L", "S", "LX", "SX", "LD", "SD")}; w["L"], w["S"] = w["N"], -w["N"]; e = 1 + np.nan_to_num(w["N"].sum(2)); w["LX"] = w["SX"] = e; w["LD"] = w["SD"] = np.full(e.shape, 6, "int8")
s("no stop, no target", avg()); w.update(keep)
T = pd.concat([P.run(Z[b], trades=True)[1].assign(b=b) for b in B]); T["pnl"] = T.wt * T.ret; T["y"] = P.days[T.i].year; T.to_parquet(P.D / "trades.parquet")
g = T.groupby("sym").pnl.sum().sort_values(ascending=False) / 16; print("trade profit, share of account", round(g.sum(), 3), "best", g.head(10).round(3).to_dict(), "worst", g.tail(4).round(3).to_dict(), "coins", len(g))
for n in (10, 25): dr = {i for i, x in enumerate(P.S) if x in set(g.index[:n])}; s(f"without the best {n} coins", avg(drop=dr))
q = T.groupby("side").agg(n=("ret", "size"), win=("ret", lambda x: (x > 0).mean()), mean=("ret", "mean"), aw=("ret", lambda x: x[x > 0].mean()), al=("ret", lambda x: x[x < 0].mean()), stop=("kind", lambda x: (x == 1).mean()), tgt=("kind", lambda x: (x == 2).mean())); print(q.round(4).to_string())
print("mean trade by year and side", T.groupby(["y", "side"]).ret.mean().unstack().round(4).to_dict()); print("coins traded a year", T.groupby("y").sym.nunique().to_dict())
btc = w["N"][P.I0:P.I1 + 1, list(P.S).index("BTCUSDT"), 0]; alt = np.nanmean(np.where(P.U & (w["LK"] >= 0), w["N"][:, :, 0], np.nan)[P.I0:P.I1 + 1], axis=1)
M = np.column_stack([np.ones(len(base)), btc, alt]); c, *_ = np.linalg.lstsq(M, base.to_numpy(), rcond=None); print("a day: alpha %.5f (%.1f%% a year), beta to bitcoin %.3f, beta to the average coin %.3f" % (c[0], 36500 * c[0], c[1], c[2]))
rng = np.random.default_rng(7); C = []; R = []; four = (3, 5, 9, 14)
for k in range(40):
    p = rng.permutation(Z.shape[2]); C.append(pd.DataFrame({b: P.run(Z[b][:, p]) for b in four}).mean(axis=1))
    if k % 2 == 0: R.append(P.run(rng.random(Z.shape[1:]).astype("float32")[None][0]))
f = lambda L: (lambda a: f"mean {a.mean():.1f} sd {a.std():.1f} best {a.max():.1f}")(np.array([P.st(r)["cagr"] for r in L]))
s("books 3 5 9 14 only", pd.DataFrame({b: P.run(Z[b]) for b in four}).mean(axis=1)); print("40 twins of those four:", f(C), "| 20 random picks:", f(R))
DS = np.load(P.D / "ds.npy")
for g_ in dict.fromkeys(P.fam):
    i = np.flatnonzero(P.fam == g_); Q = np.zeros(P.U.shape, "float32")
    for y in range(2021, 2027):
        u = P.upto(max(y, 2022)); t = np.array([P.nw(DS[k][P.START:u]) for k in i]); ys = P.yr == y
        for k, v in zip(i, t):
            if abs(v) > .5: Q[ys] += np.sign(v) * np.asarray(P.RK[k][ys], "float32")
    Q[~P.U] = 0
    s("only " + g_, P.run(Q)) if np.ptp(Q[P.I0:]) else print(g_, "never chosen")
