"""Stage 3 grid around the leaders book: trail width, first stop, names held, liquidity floor, volatility ceiling, market gate."""
from cache import *
import itertools, time
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx)
up = (F["ma50"] > F["ma200"]) & (F["Cf"] > F["ma50"]) & F["U"]; one1 = np.ones(len(idx), bool); br = F["br"]
KEY = {"mom": F["rmom"], "smooth": F["rsm"], "res": F["res"], "avg": (F["rmom"] + F["rsm"] + F["res"]) / 3}
GT = {"none": (one1, False), "bull": (F["bull"], False), "x200X": (F["x200"], True), "br4": (br > .4, False), "br4X": (br > .4, True)}
SZ = {"N7": dict(N=7, eq_w=True, wmax=1.), "N10": dict(N=10, eq_w=True, wmax=1.), "N15": dict(N=15, eq_w=True, wmax=1.), "2%": dict(risk=.02, wmax=.25)}
FL = {"all": np.ones_like(F["U"]), "5bn": F["v20"] >= 5e9, "lowvol": F["rvol"] < .8}
EX = {"t2.5": dict(tm=2.5), "t3": dict(tm=3.), "t4": dict(tm=4.), "t3s2": dict(tm=3., st=2.)}


def one(n):
    k, q, g, fl, e, z = n; K = KEY[k]; gate, ge = GT[g]; sg = up & (K >= float(q)) & (F["hi"] >= .95) & gate[:, None] & FL[fl]
    eq, T, inv = sim(P, F, sg, a, b, key=K, full=True, entry="open", gate=gate, gate_exit=ge, T=None, **EX[e], **SZ[z]); return "|".join(n), eq.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), (len(T), T.r.mean(), (T.pnl > 0).mean())


def save(X, f):
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(ME / f"data/{f}_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(ME / f"data/{f}_inv.parquet")
    M = pd.DataFrame([(x[0], *met(pd.Series(x[1], idx[a:b])), 100 * x[2].mean(), *x[3]) for x in X], columns="name cagr sh dd expo n mr win".split()); M.to_csv(ME / f"out/{f}.csv", index=False); return M


if __name__ == "__main__":
    L = list(itertools.product(KEY, ("0.9", "0.95"), GT, FL, EX, SZ)); t = time.time()
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=8))
    M = save(X, "g3"); print(len(X), "runs", round(time.time() - t), "s"); print(M.sort_values("sh").tail(5).round(2).to_string())
    M[list("kqgfez")] = M.name.str.split("|", expand=True)
    for c in "kqgfez": print(M.groupby(c)[["cagr", "sh", "dd", "expo", "mr"]].median().round(2).to_string(header=c == "k"))
