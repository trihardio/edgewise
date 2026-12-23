"""The switch as exit speed: the trailing line of the leaders book sits tight in a weak market and wide in a strong one (or the reverse); plus gates from follow-through of recent highs and foreign flow. `trail.py TAG cost lag`."""
import sys; sys.path.insert(0, "."); from sprint import *
QF = {s: rank(RK[SETS[s]].mean(axis=1)).reindex(idx).fillna(.5).to_numpy() for s in ("br50", "br+y+i", "mix5", "local")}
TM = {"2.5/2.5": (2.5, 2.5), "3/3": (3, 3), "4/4": (4, 4), "1.5/3": (1.5, 3), "1.5/4": (1.5, 4), "2/4": (2, 4), "2/6": (2, 6), "2.5/5": (2.5, 5), "3/1.5": (3, 1.5), "4/2": (4, 2)}
Cd = pd.DataFrame(C); nh60 = (Cd >= Cd.rolling(60, min_periods=50).max()) & U; ft = ((Cd / Cd.shift(10) - 1).where(nh60.shift(10, fill_value=False)).mean(axis=1)).rolling(20, min_periods=5).mean(); ft5 = ((Cd / Cd.shift(5) - 1).where(nh60.shift(5, fill_value=False)).mean(axis=1)).rolling(10, min_periods=3).mean()
fl = (FF.fnet / FF.val).reindex(idx); XG = {"br4": B4.reindex(idx).to_numpy(), "none": np.ones(len(idx), bool), "ft10>0": (ft > 0).to_numpy(), "ft10>1%": (ft > .01).to_numpy(), "ft5>0": (ft5 > 0).to_numpy(), "br4&ft10": (B4.reindex(idx).to_numpy() & (ft > 0).to_numpy()), "flow20>0": ((fl.rolling(20).mean() > 0) | fl.isna()).to_numpy(), "flow60>0": ((fl.rolling(60).mean() > 0) | fl.isna()).to_numpy(), "br4&flow20": B4.reindex(idx).to_numpy() & ((fl.rolling(20).mean() > 0) | fl.isna()).to_numpy()}


def one(n):
    s, tm, g0, N, nc = n; g = XG[g0]; q, K = CAND["lead"]; q = q & (r5 < .2) if nc == "nc" else q; q = q & g[:, None]; lo, hi_ = TM[tm]; w = lo + (hi_ - lo) * np.clip((QF[s] - .2) / .6, 0, 1); F2 = dict(F, a22=F["a22"] * w[:, None].astype("float32"))
    if lag: q, K, g = np.roll(q, lag, 0), np.roll(K, lag, 0), np.roll(g, lag)
    N = int(N[1:]); e, T, inv = sim(P, F2, q, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=g, st=5., tm=1., wmax=1 / N, k=k_); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), len(T)


if __name__ == "__main__":
    L = [x for x in itertools.product(QF, TM, XG, ("N5", "N10", "N15"), ("any", "nc")) if (x[1] not in ("2.5/2.5", "3/3", "4/4") or x[0] == "br50") and (x[2] in ("br4", "none") or x[1] in ("2.5/2.5", "3/3", "2/4"))]; t = time.time(); f = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=16))
    R = pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]); I = pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]); R.to_parquet(MYD / f"{f}_ret.parquet"); I.to_parquet(MYD / f"{f}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s")
    A = mets(R.loc["2008":].astype(float)); A["cal"] = A.cagr / A.dd; A["inv"] = I.loc["2008":].mean(); A["e"] = mets(R.loc["2008":"2016"].astype(float)).sh; A["l"] = mets(R.loc["2017":].astype(float)).sh; A["s21"] = mets(R.loc["2021":].astype(float)).sh; A[["s", "tm", "g", "N", "nc"]] = [c.split("|") for c in A.index]
    print(A[A.g.isin(["br4", "none"])].groupby("tm")[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).to_string()); print(A[A.tm.isin(["2.5/2.5", "3/3", "2/4"])].groupby("g")[["cagr", "sh", "dd", "cal", "inv", "e", "l", "s21"]].median().round(2).to_string())
    from an import chain
    for n, mk in (("fixed line, br4/none", A.tm.isin(["2.5/2.5", "3/3", "4/4"]) & A.g.isin(["br4", "none"])), ("moving line tight-weak", A.tm.isin(["1.5/3", "1.5/4", "2/4", "2/6", "2.5/5"]) & A.g.isin(["br4", "none"])), ("all", A.tm != "")):
        k = min(40, int(mk.sum()) // 3); r, p = chain(R.loc[:, mk].astype(float), I.loc[:, mk].astype(float), k); print(line(f"chain {n} best {k}", r), yrs(r))
