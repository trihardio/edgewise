"""The leaders book's plain 2027 rule (round 19) with its breadth gate on new buys replaced by each state in turn. Entry only: a shut state never forces a sale. `gate1.py N`: slots."""
import sys, time; sys.path.insert(0, "."); from rg import *
sys.path.insert(0, str(R19 / "idx52w")); ST = pd.read_parquet(D / "states.parquet"); from cache import *; from concurrent.futures import ProcessPoolExecutor
MYD = pathlib.Path(__file__).resolve().parent / "data"
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx); C = F_ = P["Cf"]; r5 = np.vstack([np.zeros((5, C.shape[1])), C[5:] / C[:-5] - 1])
BASE = (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"] & (F["hi"] >= .95) & (F["rsm"] >= .9) & (r5 < .2); W = ST.reindex(idx); N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
GG = {"none": np.ones(len(idx), bool), "br4": F["br"] > .4} | {c: (W[c].fillna(0) > .5).to_numpy() for c in W}


def one(n):
    g = GG[n]; e, T, inv = sim(P, F, BASE & g[:, None], a, b, key=F["rsm"], full=True, N=N, eq_w=True, T=None, entry="open", gate=g, st=5., tm=2.5, wmax=1 / N); return n, e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32")


if __name__ == "__main__":
    t = time.time(); print(one("br4")[1].std(), "one sim s", round(time.time() - t, 1), flush=True)
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, list(GG), chunksize=8))
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(MYD / f"gate1_{N}_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(MYD / f"gate1_{N}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s")
