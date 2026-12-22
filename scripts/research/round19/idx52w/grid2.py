"""Stage 2 grid: a standing leaders book. Every day a slot is free, buy the strongest eligible name at the next open; no fresh breakout needed.
Same outputs as grid1."""
from cache import *
import itertools, time
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx)
up = (F["ma50"] > F["ma200"]) & (F["Cf"] > F["ma50"]) & F["U"]
KEY = {"res": F["res"], "mom": F["rmom"], "smooth": F["rsm"], "mix": (F["res"] + F["rsm"] + F["r6"]) / 3}
ELG = {"q9": .9, "q95": .95}; HI = {"h85": .85, "h95": .95}
GT = {"bull": F["bull"], "x200": F["x200"], "none": np.ones(len(idx), bool)}
EX = {"t3m100": dict(tm=3., T=None), "t5m100": dict(tm=5., T=None), "m100": dict(tm=None, T=None), "m200": dict(tm=None, ma="ma200", T=None)}
SZ = {"N5": dict(N=5, eq_w=True, wmax=1.), "N10": dict(N=10, eq_w=True, wmax=1.), "2%": dict(risk=.02, wmax=.33)}


def one(n):
    k, q, h, g, e, z = n; K = KEY[k]; ge = g.endswith("X"); gate = GT[g.rstrip("X")]; sg = up & (K >= ELG[q]) & (F["hi"] >= HI[h]) & gate[:, None]
    eq, T, inv = sim(P, F, sg, a, b, key=K, full=True, entry="open", gate=gate, gate_exit=ge, **EX[e], **SZ[z]); return "|".join(n), eq.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), (len(T), T.r.mean(), (T.pnl > 0).mean())


if __name__ == "__main__":
    L = list(itertools.product(KEY, ELG, HI, ("bull", "bullX", "x200X", "none"), EX, SZ)); t = time.time()
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=8))
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(ME / "data/g2_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(ME / "data/g2_inv.parquet")
    M = pd.DataFrame([(x[0], *met(pd.Series(x[1], idx[a:b])), 100 * x[2].mean(), *x[3]) for x in X], columns="name cagr sh dd expo n mr win".split()); M.to_csv(ME / "out/g2.csv", index=False); print(len(X), "runs", round(time.time() - t), "s"); print(M.sort_values("sh").tail(8).round(2).to_string())
