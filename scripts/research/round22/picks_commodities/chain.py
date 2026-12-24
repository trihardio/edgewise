"""West: what the yearly choice from earlier years earns, by pool. Then the same with one family left out or alone."""
from combo import *
def fam(k):
    a, b = k.split("|", 1)
    if a == "own": return "stocks" if b.startswith("stocks") else "own carry" if b.startswith("carry") else "own both" if b.startswith("trend and") else "own trend"
    return f"{a} {b.split('|')[0]}"
def family_mix(P, first=1995, share=1/3, minyrs=4):
    """Each family picks its best third each January; families that made money before 2x costs get equal weight."""
    G = {}
    for k in P: G.setdefault(fam(k), {})[k] = P[k]
    Ws = {g: choose(p, first, minyrs, share)[0] for g, p in G.items()}; return Ws
if __name__ == "__main__":
    m, px, r, k, s = panel(); cost = costs(m, px.index, C); P = pd.read_pickle(D / "pool.pkl"); Q = pd.read_pickle(D / "pool2.pkl") if (D / "pool2.pkl").exists() else {}; print(len(P), len(Q))
    pools = {"everything": P, "with the other angles too": P | Q, "own only": {a: b for a, b in P.items() if a.startswith("own|")}, "ranked over all only": {a: b for a, b in P.items() if a.startswith("all|")}, "ranked in groups only": {a: b for a, b in P.items() if a.startswith("group|")},
             "own price facts": {a: b for a, b in P.items() if a.startswith("own|") and "stocks" not in a}, "stocks only": {a: b for a, b in P.items() if "stocks|" in a}, "everything but stocks": {a: b for a, b in P.items() if "stocks|" not in a}}
    out = {}
    for nm, p in pools.items():
        for sh in (1/3, .1):
            W, pk = choose(p, share=sh); q, y = book(f"{nm} best {sh:.2f}", W, r, cost); out[nm, sh] = (q, y)
            if sh > .3: print("    ", stat(y), yearly(y)); print("     2026 picks", pk[2026][:6])
    print("== families, each choosing for itself"); F = family_mix(P); Y = {}
    for g, W in F.items():
        if W.abs().sum().sum() == 0: continue
        q, y = book("family " + g, W, r, cost); Y[g] = y; out[g] = (q, y)
    M = sum(q for g, (q, y) in out.items() if g in Y) / len(Y); q, y = book("all families, equal", M, r, cost); print("    ", stat(y), yearly(y)); out["families"] = (q, y)
    w = {};
    for g in Y: z = Y[g]; w[g] = pd.Series({yr: max(sr(z[:f"{yr - 1}-12-28"]), 0) if len(z[:f"{yr - 1}-12-28"]) > 700 else 0 for yr in range(1995, 2027)}).fillna(0)
    w = pd.DataFrame(w); wt = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0); M2 = sum(out[g][0].mul(pd.Series(out[g][0].index.year, out[g][0].index).map(wt[g]).fillna(0), axis=0) for g in Y); q, y = book("families by past Sharpe", M2, r, cost); print("    ", stat(y), yearly(y)); print(wt.loc[[2000, 2010, 2018, 2026]].round(2).T.to_string())
    out["families weighted"] = (q, y); pd.to_pickle(out, D / "chain.pkl")
