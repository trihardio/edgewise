"""Stage 4 grid: the leaders book with concentration, winners' pyramids, a no-chase filter and more market gates. `python grid4.py TAG cost lag`."""
from cache import *
import itertools, time
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx); br, C = F["br"], P["Cf"]; one1 = np.ones(len(idx), bool)
r5 = np.vstack([np.zeros((5, C.shape[1])), C[5:] / C[:-5] - 1]); UP = (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"] & (F["hi"] >= .95)
GT = {"none": one1, "br3": br > .3, "br4": br > .4, "x50": F["x50"], "bull": F["bull"]}
k_, lag = (float(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1., 0)


def one(n):
    q, g, N, py, ch, st, tm = n; N = int(N[1:]); s = UP & (F["rsm"] >= float(q)) & GT[g][:, None]
    if ch == "nc": s = s & (r5 < .2)
    K = F["rsm"]
    if lag: s = np.roll(s, lag, 0); K = np.roll(K, lag, 0)
    kw = dict(pyr=1., pmax=1, padd=.5, wmax=2 / N) if py == "py" else dict(wmax=1 / N)
    e, T, inv = sim(P, F, s, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=GT[g], st=float(st[1:]), tm=float(tm[1:]), k=k_, **kw); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), (len(T), T.r.mean(), (T.pnl > 0).mean())


if __name__ == "__main__":
    f = sys.argv[1]; L = list(itertools.product(("0.85", "0.9", "0.95"), GT, ("N5", "N7", "N10", "N15"), ("p0", "py"), ("any", "nc"), ("s3", "s5"), ("t2.5", "t3", "t4"))); t = time.time()
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=8))
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(ME / f"data/{f}_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(ME / f"data/{f}_inv.parquet")
    M = pd.DataFrame([(x[0], *met(pd.Series(x[1], idx[a:b])), 100 * x[2].mean(), *x[3]) for x in X], columns="name cagr sh dd expo n mr win".split()); M.to_csv(ME / f"out/{f}.csv", index=False); print(f, len(X), "runs", round(time.time() - t), "s; median", M[["cagr", "sh", "dd", "expo", "mr"]].median().round(2).to_dict(), "share with Sharpe > 1:", (M.sh > 1).mean())
    M[list("qgNpcst")] = M.name.str.split("|", expand=True)
    if f == "g4":
        for c in "qgNpcst": print(M.groupby(c)[["cagr", "sh", "dd", "expo", "mr"]].median().round(2).to_string(header=c == "q"))
