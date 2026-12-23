"""Regime book on single stocks: a smoothed regime score with a wide switch (on above hi, off below lo of its own three-year rank) decides if money is in at all; ranked momentum decides in what.
`sprint.py TAG cost lag`. Engine, fills, lots, limits, ticks and fees: round19/idx52w/sim.py."""
import sys, time, itertools; sys.path.insert(0, "."); from dial import *
FF, YY, cash, idx0 = load(); RK = rank(feats(FF, YY)); X200 = (FF.X > FF.X.rolling(200).mean()); B4 = FF.br50 > .4; del YY
sys.path.insert(0, str(R19 / "idx52w")); from cache import *; from concurrent.futures import ProcessPoolExecutor
MYD = pathlib.Path(__file__).resolve().parent / "data"
SETS = {"br50": ["br50"], "br+y": ["br50", "y60"], "br+y+i": ["br50", "y60", "idr60"], "mix5": ["br50", "y60", "idr60", "eem", "rv"], "local": ["br50", "br200", "nhnl", "x200", "y60", "spr200", "idr60", "rv"], "localnoy": ["br50", "br200", "nhnl", "x200", "idr60", "rv"], "all": list(RK.columns.drop(["flow", "flow60"]))}
HY = {"5/3": (.5, .3), "6/4": (.6, .4), "7/5": (.7, .5), "8/5": (.8, .5)}
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2007-07-01")), len(idx); C = P["Cf"]; k_, lag = (float(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1., 0)
U = pd.DataFrame(F["U"]); rk = lambda x: pd.DataFrame(x).where(U).rank(axis=1, pct=True).to_numpy("float32"); lagk = lambda n: np.vstack([np.full((n, C.shape[1]), np.nan, "float32"), C[n:] / C[:-n] - 1]); r5 = lagk(5)
v = pd.DataFrame(F["val"].astype("float32")); sg = (v.rolling(20).mean() / v.rolling(120, min_periods=60).mean()).to_numpy("float32"); r20 = rk(lagk(20)); hi = rk(F["hi"]); fast_ = rk(np.nanmean(np.stack([F["rsm"], r20, hi, rk(sg)]), 0)); del v, sg
UP = (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"]; CAND = {"lead": (UP & (F["hi"] >= .95) & (F["rsm"] >= .9), F["rsm"]), "fast": ((C > F["ma50"]) & F["U"] & (fast_ >= .9), fast_), "r20": ((C > F["ma50"]) & F["U"] & (F["hi"] >= .8) & (r20 >= .9), r20)}


def gate(s, h):
    if s == "none": return np.ones(len(idx), bool)
    if s == "x200": return X200.reindex(idx).to_numpy()
    if s == "br4": return B4.reindex(idx).to_numpy()
    q = rank(RK[SETS[s]].mean(axis=1)); lo_, hi_ = HY[h][1], HY[h][0]; g = pd.Series(np.where(q > hi_, 1., np.where(q < lo_, 0., np.nan)), q.index).ffill().fillna(1); return (g.reindex(idx) > .5).to_numpy()
GATES = {(s, h): gate(s, h) for s in SETS for h in HY} | {(s, "-"): gate(s, "-") for s in ("none", "x200", "br4")}


def one(n):
    s, h, ex, c, N, tm, nc = n; g = GATES[(s, h)]; q, K = CAND[c]; N = int(N[1:]); q = q & (r5 < .2) if nc == "nc" else q; q = q & g[:, None]
    if lag: q, K, g = np.roll(q, lag, 0), np.roll(K, lag, 0), np.roll(g, lag)
    e, T, inv = sim(P, F, q, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=g, gate_exit=ex == "x", st=5., tm=float(tm[1:]), wmax=1 / N, k=k_); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), len(T)


if __name__ == "__main__":
    L = [(s, h, ex, c, N, tm, nc) for (s, h) in GATES for ex in "ox" for c in CAND for N in ("N5", "N10", "N15") for tm in ("t2.5", "t3.5") for nc in ("any", "nc")]; t = time.time(); f = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=16))
    pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).to_parquet(MYD / f"{f}_ret.parquet"); pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]).to_parquet(MYD / f"{f}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s; trades a year, median", np.median([x[3] for x in X]) / 19.4)
