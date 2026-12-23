"""luck.py <idx|coin|us> <seed0> <n>: the whole procedure on another name's attention (columns swapped once per draw), chain returns saved. seed0 = x: the variants instead (late, 2x cost, no attention)."""
import sys
mk, s0, n = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0
from rv import *
from joint import wd, picks
out = {}


def perm(A, seed):
    c = np.flatnonzero(np.isfinite(next(iter(A.values()))).any(0) if not isinstance(next(iter(A.values())), pd.DataFrame) else next(iter(A.values())).notna().any().to_numpy()); p = np.random.default_rng(seed).permutation(c); q = np.arange(next(iter(A.values())).shape[1]); q[c] = p; return q


if mk == "idx":
    import i1; M, Mo = i1.att(), i1.att(True)
    def go(M, Mo, k=1.0, lag=0, own=None):
        R = []
        for X, y0 in ((M, 1), (Mo, 0)):
            ok = X["a3"].notna() & X["a28"].notna() & (X["yoy28"].notna()); ok = ok if own is None else ok & own[1 - y0]; X = {a: b.shift(lag) for a, b in X.items()} if lag else X; R.append(i1.grid(i1.ranked(X, i1.liq & ok), k))
        G, Go = R[0]["2016-07":], R[1]["2008-12":"2013-08"]; return chain(G, 2019, pre=Go[G.columns])[0]
    own = [X["a3"].notna() & X["a28"].notna() & X["yoy28"].notna() for X in (M, Mo)]
    if s0 == "x":
        out["real"] = go(M, Mo); out["late"] = go(M, Mo, lag=1); out["cost2"] = go(M, Mo, 2.0)
        def none(k=1.0):
            G = []; nz = pd.DataFrame(np.random.default_rng(1).random(i1.c.shape), i1.D, i1.N)
            for o in own: G.append(i1.grid({"none": (i1.liq & o).astype(float)}, k, rnd=nz))
            return chain(G[0]["2016-07":], 2019, pre=G[1]["2008-12":"2013-08"])[0]
        out["none"] = none()
    else:
        for s in range(int(s0), int(s0) + n):
            P = []
            for X in (M, Mo): q = perm(X, s); P.append({a: pd.DataFrame(b.to_numpy()[:, q], b.index, b.columns) for a, b in X.items()})
            out[f"s{s}"] = go(*P, own=own)
elif mk == "coin":
    import c1; ids = [c1.sym[k] for k in c1.use]; v2 = c1.v.reindex(pd.date_range(c1.v.index[0], c1.C.index[-1])); MM = measures(v2.astype("float64")); has = c1.C.notna()
    def go(MM, k=1.0, lag=0):
        M = {a: pd.DataFrame({s: x[c1.sym[s]] for s in c1.use}).reindex(c1.C.index).shift(lag) for a, x in MM.items()}; ok = M["a3"].notna(); uu = c1.u & ok; R = {a: x.where(uu).rank(axis=1, pct=True) for a, x in M.items()}; R["mix"] = (sum(R[a].fillna(.5) for a in M) / 3).where(uu).rank(axis=1, pct=True)
        return chain(c1.grid(R, k)["2020-07":].apply(wd), 2022)[0]
    if s0 == "x":
        out["real"] = go(MM); out["late"] = go(MM, lag=1); out["cost2"] = go(MM, 2.0); ok = pd.DataFrame({s: MM["a3"][c1.sym[s]] for s in c1.use}).reindex(c1.C.index).notna(); out["none"] = chain(c1.grid({"none": ok.where(ok)}, ths=(None,))["2020-07":].apply(wd), 2022)[0]
    else:
        ids = [i for i in MM["a3"] if i in set(ids)]
        for s in range(int(s0), int(s0) + n): p = np.random.default_rng(s).permutation(ids); out[f"s{s}"] = go({a: pd.DataFrame({i: x[j] for i, j in zip(ids, p)}) for a, x in MM.items()})
else:
    import u1; A = u1.feats(); ok = np.isfinite(A["yoy28"]) & np.isfinite(A["a3"]) & np.isfinite(A["a28"]); K = np.flatnonzero((u1.uni & ok).any(0)); print("columns", len(K)); A = {a: x[:, K] for a, x in A.items()}; ok = ok[:, K]; u1.uni = u1.uni[:, K]; u1.oo = u1.oo[:, K]; u1.MOM = {a: x[:, K] for a, x in u1.MOM.items()}; u1.N = len(K)
    go = lambda A, ok, k=1.0: chain(u1.grid(A, ok, k)["2016-07":].iloc[:-1], 2019)[0]
    if s0 == "x":
        out["real"] = go(A, ok); sh = lambda x: np.vstack([np.full((1, x.shape[1]), np.nan, "f4"), x[:-1]]); out["late"] = go({a: sh(x) for a, x in A.items()}, ok); out["cost2"] = go(A, ok, 2.0); out["none"] = chain(u1.grid(A, ok, base=True)["2016-07":].iloc[:-1], 2019)[0]
    else:
        for s in range(int(s0), int(s0) + n): q = np.random.default_rng(s).permutation(len(K)); B = {a: x[:, q] for a, x in A.items()}; out[f"s{s}"] = go(B, ok & np.isfinite(B["yoy28"]) & np.isfinite(B["a3"]) & np.isfinite(B["a28"]))
pd.DataFrame(out).to_parquet(ME / f"data/luck_{mk}_{s0}.parquet")
for a, x in out.items(): line(f"{mk} {a}", x["2019-04":], 261)
