"""Stage 1 grid: which signals, which strength filter, how slow the exit, how concentrated, pyramids. One continuous run each, 2006 on.
Saves daily return and invested share per version; the yearly choice happens later in chain.py."""
from cache import *
import itertools, time
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx); bull = F["bull"][:, None]; x2 = F["x200"][:, None]
nh = F["newhi"] & bull & (F["ma50"] > F["ma200"]); re = F["new50"] & (F["hi"] >= .9) & bull & (F["ma50"] > F["ma200"]) & (F["mom"] > .269)
SIG = {"v10": S["v10"], "alt": S["alt"], "v10alt": S["v10"] | S["alt"], "all3": S["v10"] | S["alt"] | S["calm"], "nh": nh, "nhyr": nh & (F["mom"] > .269), "re": re}
RES = {"r0": -1, "r7": .7, "r9": .9}
EX = {"base": dict(), "t5": dict(tm=5., T=None), "m100": dict(tm=None, T=None), "m200": dict(tm=None, ma="ma200", T=None), "t8m200": dict(tm=8., ma="ma200", T=None)}
SZ = {"1%": dict(), "2%": dict(risk=.02, wmax=.33), "N5": dict(N=5, eq_w=True, wmax=1.), "N10": dict(N=10, eq_w=True, wmax=1.)}
PY = {"p0": dict(), "p2": dict(pyr=1., pmax=2)}


def one(n):
    s, r, e, z, p = n; sg = SIG[s] & (F["res"] >= RES[r]) if r != "r0" else SIG[s]; kw = {**EX[e], **SZ[z], **PY[p]}
    if p == "p2" and z[0] == "N": kw["eq_w"] = True; kw["N"] = kw["N"]; kw["wmax"] = 2 / kw["N"]; kw["padd"] = .5      # half units on winners, up to twice a slice
    eq, T, inv = sim(P, F, sg, a, b, key=F["res"], full=True, **kw); return "|".join(n), eq.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), (len(T), T.r.mean(), (T.pnl > 0).mean())


if __name__ == "__main__":
    L = list(itertools.product(SIG, RES, EX, SZ, PY)); t = time.time()
    if len(sys.argv) > 1: L = L[:: len(L) // 8]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=8))
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(ME / "data/g1_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(ME / "data/g1_inv.parquet")
    M = pd.DataFrame([(x[0], *met(pd.Series(x[1], idx[a:b])), 100 * x[2].mean(), *x[3]) for x in X], columns="name cagr sh dd expo n mr win".split()); M.to_csv(ME / "out/g1.csv", index=False); print(len(X), "runs", round(time.time() - t), "s"); print(M.sort_values("sh").tail(8).round(2).to_string())
