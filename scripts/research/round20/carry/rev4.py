"""One-account reverse carry, opening only when the loan market shows it was working: the last rate seen was above 6% a year (someone is borrowing; the 1% floor means
nobody can or wants to) and not at one of OKX's ceilings (lending 100%, 200% or 365%: the pool is empty). Rolling chain, stresses, slots, trades."""
import pickle, sys, numpy as np, pandas as pd, eng as E, rev2 as R, rev3
def open_market(floor=.06):
    cap, last = {}, {}
    for f in (E.D / "borrow").glob("*.parquet"):
        s = pd.read_parquet(f).lend; hi = np.abs(s.to_numpy()[:, None] - np.array([1.0, 2.0, 3.65])).min(1) < .003
        cap[f.stem] = pd.Series(hi, s.index).resample("D").max(); last[f.stem] = s.resample("D").min()
    c = pd.DataFrame(cap).reindex(E.IDX).astype(float).ffill(limit=8).shift(1); l = pd.DataFrame(last).reindex(E.IDX).ffill(limit=8).shift(1)
    return (c == 0) & (l / .85 > floor)
def arrays(M, extra=1.0):
    B = R.arrays(("okx",), extra); m = np.stack([M[c].to_numpy() for c in B["coin"]], 1); B["ok"] = B["ok"] & m; return B
if __name__ == "__main__":
    R.okx(); V = ("okx",); tb = R.tb; M = open_market(); B = arrays(M); print("coin-days that may open: before", int(R.arrays(V)["ok"]["2024":].sum()) if False else "", int(B["ok"].sum()))
    out = R.grid(B, V)
    for g, v in out.items(): print("rev4 one", g, list(E.stats(v[0], tb).values()), list(E.years(v[0]).values()), "dep", round(float(v[1].mean()), 2))
    x, pick = R.chain(out); print("picks", pick); R.line("chain", x); pickle.dump((x, pick), open(E.D / "rev_one_open.pkl", "wb")); same = lambda z: pd.concat([z[p][0][str(y)] for y, p in pick.items()])
    for n, k in (("2x costs", dict(k=2)), ("3x costs", dict(k=3)), ("one day late", dict(lag=1))): R.line(n, same(R.grid(B, V, **k)))
    for i in range(3): R.line(f"random pairs {i}", E.run(B, R.sig(B, V, 3), tb, "2025-01-01", R.END, slots=5, hold=5, rand=i, gross=.3)[0])
    R.line("borrow 1.5x dearer", same(R.grid(arrays(M, 1.5), V))); R.line("borrow 2x dearer", same(R.grid(arrays(M, 2), V)))
    for w in ("BARD", "AXS", "AVNT"): B["ok"][:, B["coin"] == w] = False
    R.line("without BARD, AXS, AVNT", same(R.grid(B, V)))
