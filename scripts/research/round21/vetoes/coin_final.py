"""Rolling choice of coin flags: each January keep every flag whose average gain over the five books in earlier years has t > 1, ban the union in the next year. coin_final.py picks | coin_final.py <book>"""
import sys, json, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; BK = ("flow", "picker", "rotation", "lean", "ml"); a = sys.argv[1]
if a == "picks":
    L = {b: pd.concat([pd.read_parquet(ME / f"data/coin_{b}.parquet"), pd.read_parquet(ME / f"data/coin_{b}_2.parquet").drop(columns=["base", "base2", "bu2"])], axis=1) for b in BK}; L = {b: x.loc[:, ~x.columns.duplicated()] for b, x in L.items()}
    KN = [c[:-7] for c in L["flow"].columns if c.endswith("|refill") and "+" not in c and c != "mission|refill"]; D = {k: pd.DataFrame({b: L[b][f"{k}|refill"] - L[b].base for b in BK if f"{k}|refill" in L[b]}).fillna(0).mean(axis=1) for k in KN}; P = {}
    for y in range(2024, 2027):
        P[y] = []
        for k, d in D.items(): d = d["2023":str(y - 1)]; d = d if len(d) else d; t = d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0; P[y] += [k] if t > 1 else []
    print(P); json.dump(P, open(ME / "data/coin_picks.json", "w")); sys.exit()
sys.argv = ["x"]; from coin_books import *
D, names, W, lag, f = BOOKS[a](); pos = {}; [pos.setdefault(bare(n), []).append(i) for i, n in enumerate(names)]; F = pd.read_parquet(ME / "data/coin_flags.parquet"); P = json.load(open(ME / "data/coin_picks.json")); rng = np.random.default_rng(4)
E = {k: [(D.searchsorted(q.d0) + lag, j, int(q.n)) for q in g.itertuples() for j in pos.get(q.coin, ()) if q.d0 >= D[0]] for k, g in F.groupby("kind")}
def mk(L): M = np.zeros(W.shape, bool); [M.__setitem__((slice(s, s + n), j), True) for s, j, n in L]; return M
def yearly(get): M = np.zeros(W.shape, bool); [M.__setitem__(D.year == int(y), get(ks)[D.year == int(y)]) for y, ks in P.items() if ks]; return M
def twin(L, M):
    G = []
    for s, j, n in L:
        w = np.flatnonzero(W[s:s + n, j] > 1e-6)
        if len(w): c = np.flatnonzero((W[s + w[0]] > 1e-6) & ~M[s + w[0]]); G += [(s, rng.choice(c), n)] if len(c) else []
    return G
Mf = mk(E["borrow"] + E["unlock30d5"]); Mr = yearly(lambda ks: mk(sum((E[k] for k in ks), []))); R = {f"base|{c}": f(W, float(c)) for c in (1, 2)}
for c in (1, 2): R[f"list|{c}"], R[f"rolling|{c}"] = f(ban(W, Mf), float(c)), f(ban(W, Mr), float(c))
for k in range(100):
    R[f"list|r{k}"] = f(ban(W, mk(twin(E["borrow"] + E["unlock30d5"], Mf))))
    if k < 60: R[f"rolling|r{k}"] = f(ban(W, yearly(lambda ks: mk(twin(sum((E[q] for q in ks), []), Mr)))))
pd.DataFrame(R).to_parquet(ME / f"data/coinf_{a}.parquet"); s0 = R["base|1"]
for n in ("list", "rolling"): z = R[f"{n}|1"] - s0; print(a, n, "base %.1f/%.2f/%.0f" % st(s0["2023":]), "vetoed %.1f/%.2f/%.0f" % st(R[f"{n}|1"]["2023":]), "2x %.1f -> %.1f" % (st(R["base|2"]["2023":])[0], st(R[f"{n}|2"]["2023":])[0]), "by year", " ".join(f"{100 * v:+.1f}" for v in z.groupby(z.index.year).sum()), flush=True)
