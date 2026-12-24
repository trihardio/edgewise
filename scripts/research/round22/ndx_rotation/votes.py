"""Rolling proof of the vote books. A version = which strength measures vote x names each may name x how often x how late to sell x weighting x size floor x share kept in QQQ x swing limit. Each January from 2014 the best five by Sharpe on 2011 to last December run side by side for the year. -> data/votes.npz"""
import sys
from sim import *
from gate import gate, voltgt
from chain import score, chain
SETS = {"6m": ["r126", "r126_21", "rm126"], "12m": ["r252_21", "sr252", "rm252", "rel252"], "all": ["r126", "r126_21", "rm126", "r252_21", "sr252", "rm252", "rel252", "hi252"]}
def build():
    X, nm = [], []
    for H in (5, 21, 63):
        b = np.load(D / f"strong_{H}.npz"); d = dict(zip(b["nm"].astype(str), b["X"].astype("f8")))
        for s, ks in SETS.items():
            for U in (40, 200):
                for N in (3, 5, 7, 10, 15):
                    for kf in (1, 2, 3):
                        for how in ("eq", "scap"):
                            k = [f"{x}|{U}|{H}|{N}|{kf}|{how}" for x in ks]
                            if k[0] in d: X.append(np.mean([d[x] for x in k], 0)); nm.append(f"{s}|{U}|{H}|{N}|{kf}|{how}")
    return np.array(X), np.array(nm)
if __name__ == "__main__":
    X, nm = build(); print(len(nm), "vote books"); A = [X]; names = [np.char.add(nm, "|stock")]
    A.append(.5 * X + .5 * qqq); names.append(np.char.add(nm, "|half QQQ")); v = pd.DataFrame(X.T).rolling(21, min_periods=10).std().values * 252 ** .5; g = np.clip(np.nan_to_num(.25 / v), 0, 1); g = np.round(g / .1) * .1; w = np.zeros_like(g); w[2:] = g[:-2]; A.append((w * X.T + (1 - w) * bil[:, None] - np.abs(np.diff(w, axis=0, prepend=0)) * COST).T); names.append(np.char.add(nm, "|vol 25%"))
    Z = np.vstack(A).astype("f4"); zn = np.concatenate(names); np.savez(D / "votes.npz", X=Z, nm=zn); show("QQQ 2014", qqq, a=2014); res = {}
    pools = {"stock only": np.arange(len(nm)), "stock, vol limit": np.r_[np.arange(len(nm)), np.arange(2 * len(nm), 3 * len(nm))], "everything": np.arange(len(zn))}
    for pn, ix in pools.items():
        for how in ("sharpe", "ir", "alpha", "cagr"):
            for k in (5, 20): r, p = chain(Z[ix], zn[ix], 2014, k, how, 2011); res[f"{pn}|{how}|{k}"] = r; show(f"{pn} {how} {k}", r, a=2014)
        r, p = chain(Z[ix], zn[ix], 2014, 5, "sharpe", 2011); print("   ", {y: p[y][0] for y in (2014, 2017, 2020, 2023, 2026)}); print("   ", years(r, 2014))
    print("all books, average:", years(X.mean(0), 2014)); show("average of all vote books", X.mean(0), a=2014); np.savez(D / "votes_chain.npz", **{k: v.astype("f4") for k, v in res.items()}); log("vote books, rolling choice", 3 * len(nm), "3 vote sets x 2 floors x 5 counts x 3 rhythms x 3 keep x 2 weightings x (stock, half QQQ, 25% swing limit)", "see NOTES")
