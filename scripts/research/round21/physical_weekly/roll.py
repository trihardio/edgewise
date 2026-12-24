"""Rolling choice: each January rank all versions of a pool on past Sharpe at twice the costs (data to 28 December), hold the best third with equal risk for the year."""
from lib import *
def pool(F, ret=None, **a):
    """Weights and daily results of each version at about 10% risk."""
    P = {}
    for k, f in F.items():
        f = f.astype(float); W = size(f, ret=ret); y2 = run(W, k=2., ret=ret, **a); P[k] = (W.fillna(0), y2)
    return P
def choose(P, first=1995, minyrs=4, share=1/3, seed=None, shift=0):
    """Average weights of the chosen versions, year by year."""
    cols = sorted({c for W, _ in P.values() for c in W}); ix = next(iter(P.values()))[0].index; O = pd.DataFrame(0., ix, cols); picks = {}; rng = np.random.default_rng(seed)
    for yr in range(first, 2027):
        past = slice(None, f"{yr - 1}-12-28"); sc = {}
        for k, (W, y2) in P.items():
            z = y2[past]; nz = np.flatnonzero(z.to_numpy())
            if len(nz) > 252 * minyrs * .85: s = sr(z.iloc[nz[0]:]); sc[k] = s
        ok = [k for k in sorted(sc, key=sc.get, reverse=True) if sc[k] > 0]; n = max(1, int(np.ceil(len(sc) * share))) if sc else 0
        ok = list(rng.choice(sorted(sc), min(n, len(sc)), replace=False)) if seed is not None else ok[:n]; picks[yr] = ok
        for k in ok: W = P[k][0].loc[str(yr)]; O.loc[W.index, W.columns] += W.to_numpy() / len(ok)
    return O, picks
def scale(W, target=.10, cap=1.0, ret=None, **a):
    """Whole book to a target risk from its own last 60 days (known by the close), then total size at most cap."""
    y = run(W, k=0, ret=ret, **a); v = (y.rolling(60, min_periods=30).std() * ANN).clip(lower=.01); q = W.mul((target / v).clip(upper=4), axis=0) if target else W
    g = q.abs().sum(axis=1); return q.mul((cap / g).clip(upper=1).where(g > 0, 0), axis=0)
def yearly(y): return " ".join(f"{str(a)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for a, g in y.groupby(y.index.year))
def nobest(y): b = y.groupby(y.index.year).sum().idxmax(); return sr(y[y.index.year != b])
def report(nm, W, ret=None, start=None, **a):
    y = run(W, ret=ret, **a); L = live(y); L = L[start:] if start else L; y2 = run(W, k=2., ret=ret, **a)[L.index[0]:]
    print(f"{nm}: {stat(L)} 2x {stat(y2)['sr']} without best year {nobest(L):.2f} | 95-09 {sr(L[:'2009']):.2f} 10-17 {sr(L['2010':'2017']):.2f} 18-26 {sr(L['2018':]):.2f} 23-26 {sr(L['2023':]):.2f} | gross {W[L.index[0]:].abs().sum(axis=1).mean():.2f}\n   {yearly(L)}", flush=True); return L
if __name__ == "__main__":
    F = pd.read_pickle(D / "crops.pkl"); P = pool(F); print(len(P), "versions")
    for sh in (1/3, .1, 1.):
        W, pk = choose(P, share=sh); report(f"all crops versions, best {sh:.2f}, 1x cap", scale(W))
    W, pk = choose(P); print({y: pk[y][:5] for y in (1996, 2005, 2010, 2015, 2020, 2026)}); report("same, cap 3x at 10% risk", scale(W, cap=3))
    for nm, pre in (("inspections only", "insp|blend insp"), ("sales only", "sales|shipped|owed|sold|fewer|blend sales|blend shipped|blend owed|blend all"), ("logistics only", "ships|barge|railcar")):
        import re; W, _ = choose({k: v for k, v in P.items() if re.match(pre, k)}); report(nm, scale(W))
    n = [sr(live(run(scale(choose(P, seed=s)[0])))) for s in range(20)]; print("random third of the same pool, 20 times:", np.round(np.percentile(n, [5, 50, 95]), 2))
