"""52-week Leaders (average of the best 40 of 1,440 versions each January) and Leaders Five (one five-stock version) on both tables. r_leaders.py pick: chains and the versions they used; r_leaders.py wd: the same picks with write-downs."""
import sys, pathlib, json; D = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; O = D / "out"
sys.path.insert(0, str(D / "mirror/old/scripts/research/round19/review_idx52w"))
import numpy as np, pandas as pd; from chain import m, Y
def grids(v, wd="none"):
    if v == "old" and wd == "none": r = pd.read_parquet(D / "mirror/old/scripts/research/round19/review_idx52w/data/m4.parquet"); i = pd.read_csv(D / "mirror/old/scripts/research/round19/review_idx52w/data/m4_inv.csv", index_col=0).iloc[:, 0]
    else: f = [q for q in (.85, .9, .95) if (O / f"L_{v}_{wd}_{q}.parquet").exists()]; r = pd.concat([pd.read_parquet(O / f"L_{v}_{wd}_{q}.parquet") for q in f], axis=1); i = pd.concat([pd.read_csv(O / f"L_{v}_{wd}_{q}_inv.csv", index_col=0).iloc[:, 0] for q in f])
    return r["2006":"2026-12-21"].astype(float), i
def picks(r, K=1, how="sharpe"):
    X = r.to_numpy(); yr = r.index.year; N = np.array([c.split("|") for c in r.columns]); P = {}
    for y in range(2011, 2027):
        p = X[yr < y]; s = p.mean(0) / (p.std(0) + 1e-9)
        if how == "plateau": s = sum(pd.Series(s).groupby(N[:, i]).transform("mean") for i in range(N.shape[1])).to_numpy()
        P[y] = list(r.columns[np.argsort(-s, kind="stable")[:K]])
    return P
def chain(r, inv, P, sw=.007):
    out = []; w0 = {}
    for y, p in P.items(): q = r.loc[r.index.year == y, p].mean(axis=1).copy(); w = {k: 1 / len(p) for k in p}; q.iloc[0] -= sw * sum(abs(w.get(k, 0) - w0.get(k, 0)) * inv[k] for k in set(w) | set(w0)) if w0 else 0; w0 = w; out.append(q)
    return pd.concat(out)
def say(n, z): ys = (1 + z).groupby(z.index.year).prod().nlargest(2).index; print(f"{n:34}", m(z), "ex best", m(z[z.index.year != ys[0]])[0], "ex two", m(z[~z.index.year.isin(ys)])[0], *Y(z), flush=True)
if __name__ == "__main__":
    out = {}
    for v in ("old", "new"):
        r, inv = grids(v); five = [c for c in r.columns if "|N5|py|" in c]; P = {"leaders": picks(r, 40), "five": picks(r[five], 1, "plateau")}
        if sys.argv[1] == "pick": json.dump(sorted({k for q in P.values() for p in q.values() for k in p}), open(O / f"L_picks_{v}.json", "w")); print(v, "versions used", len(json.load(open(O / f"L_picks_{v}.json"))), "median of all, 2011 on", np.median([m(r[c]["2011":])[0] for c in r.columns[::7]]))
        for b, p in P.items():
            out[f"{v}|{b}|none"] = z = chain(r, inv, p); say(f"{v} {b} as reviewed", z)
            if sys.argv[1] == "wd":
                for wd in ("0.5", "0.9", "1.0", "2x"): x, i2 = grids(v, wd); out[f"{v}|{b}|{wd}"] = z = chain(x, inv, p); say(f"{v} {b} idle 60 -{wd}", z)
    pd.DataFrame(out).to_parquet(O / "L_chain.parquet")
