"""The switch at no extra turnover: only the size of each NEW position follows the score. Leaders rule, slot = multiplier / N by fifths of the score. `slot.py TAG cost lag`."""
import sys; sys.path.insert(0, "."); from sprint import *
Q = {s: np.ceil(rank(RK[c].mean(axis=1)).reindex(idx) * 5).fillna(3).to_numpy(int) for s, c in SETS.items()}
MP = {"flat": (1, 1, 1, 1, 1), "half-low": (.5, .5, 1, 1, 1), "ramp": (.4, .55, .7, .85, 1), "steep": (0, .33, .67, 1, 1), "tilt": (.5, .75, 1, 1.25, 1.5), "tilt2": (0, .5, 1, 1.5, 2), "top": (0, 0, 0, 1, 2), "anti": (1.5, 1.25, 1, .75, .5)}
A14 = F["a14"]; ATRP = 5. * A14 / C


def one(n):
    s, mp, g0, N, tm, nc = n; g = GATES[(g0, "-")]; q, K = CAND["lead"]; N = int(N[1:]); q = q & (r5 < .2) if nc == "nc" else q; q = q & g[:, None]; w = np.array(MP[mp])[Q[s] - 1] / N; q = q & (w > 0)[:, None]; SZ = (w[:, None] * ATRP)
    if lag: q, K, g, SZ = np.roll(q, lag, 0), np.roll(K, lag, 0), np.roll(g, lag), np.roll(SZ, lag, 0)
    e, T, inv = sim(P, F, q, a, b, key=K, full=True, N=N, eq_w=False, risk=1., size=SZ, T=None, entry="open", gate=g, st=5., tm=float(tm[1:]), wmax=2.2 / N, k=k_); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), len(T)


if __name__ == "__main__":
    L = [x for x in itertools.product(SETS, MP, ("none", "br4"), ("N5", "N10", "N15"), ("t2.5", "t3.5"), ("any", "nc")) if x[1] != "flat" or x[0] == "br50"]; t = time.time(); f = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=16))
    R = pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]); I = pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]); R.to_parquet(MYD / f"{f}_ret.parquet"); I.to_parquet(MYD / f"{f}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s")
    A = mets(R.loc["2008":].astype(float)); A["cal"] = A.cagr / A.dd; A["inv"] = I.loc["2008":].mean(); A["e"] = mets(R.loc["2008":"2016"].astype(float)).sh; A["l"] = mets(R.loc["2017":].astype(float)).sh; A[["s", "mp", "g", "N", "tm", "nc"]] = [c.split("|") for c in A.index]
    print(A.groupby(["g", "mp"])[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).to_string()); print(A[A.mp.isin(["half-low", "ramp", "steep", "tilt", "tilt2"])].groupby("s")[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).to_string())
    from an import chain
    for n, mk in (("flat", A.mp == "flat"), ("score-sized", ~A.mp.isin(["flat", "anti"])), ("anti", A.mp == "anti")):
        k = min(40, int(mk.sum()) // 3); r, p = chain(R.loc[:, mk].astype(float), I.loc[:, mk].astype(float), k); print(line(f"chain {n} best {k}", r), yrs(r))
