"""What the picks are made of, and whether a one-line factor or another round 20 book is the same thing. what.py kind tag"""
import sys; KIND, tag_ = sys.argv[1:3]; sys.argv = [sys.argv[0], tag_]
from s5 import *
from collections import Counter
x = pd.read_csv(ME / f"returns_miner_{KIND}.csv", index_col=0, parse_dates=True).ret[:"2026-11-30"]; w = lambda s: (1 + s).resample("W").prod() - 1; F = pickle.load(open(ME / f"data/s1_{tag}.pkl", "rb")); P = Panel(end="2026-12-01")  # noqa: E731
base = Counter(P.names[a] for f in F for op, a, b in f[0] if op == 0); tb = sum(base.values()); C1 = Counter(); nt = 0
for y in range(2022, 2027):
    k, _ = divf(G, C, yb[y], 100, .2); c = Counter(P.names[a] for i in k for op, a, b in F[i][0] if op == 0); C1 += c
    if y in (2024, 2026): print(y, [P.txt(F[i])[:95] for i in k[:2]])
tc = sum(C1.values()); print("over-used terminals", [(k, round(v / tc / (base[k] / tb), 1), v) for k, v in sorted(C1.items(), key=lambda q: -q[1] / base[q[0]]) if v > 12][:12])
T_ = {n: i for i, n in enumerate(P.names)}; K = [(O["NEUK"], T_["Ktk"], 3)] if KIND == "new" else []; lc, R_ = T_["lc"], (O["RANK"], 0, 0); fac = {f"momentum {d}d": [(0, lc, 0), (O["DELTA"], d, 0), R_] for d in (3, 7, 14, 28, 60)} | {"low vol": [(0, T_["vo"], 0), R_], "size": [(0, T_["sz"], 0), R_], "age": [(0, T_["ag"], 0), R_], "beta": [(0, T_["be"], 0), R_], "open interest / volume": [(0, T_["oiq"], 0), R_], "retail long share": [(0, T_["ls"], 0), R_], "top trader positions": [(0, T_["ttp"], 0), R_], "taker 7d": [(0, T_["tk"], 0), (O["MEAN"], 7, 0), R_], "funding 7d": [(0, T_["fu"], 0), (O["MEAN"], 7, 0), R_], "illiquidity": [(0, T_["am"], 0), (O["MEAN"], 14, 0), R_], "distance to 60d high": [(0, T_["lc"], 0), (O["MAXR"], 60, 0), R_], "spot share": [(0, T_["sq"], 0), (O["MEAN"], 7, 0), R_]}
g, c, _ = P.many([(v + K, 0, 0, 7) for v in fac.values()]); f = pd.DataFrame(g.T, P.idx, list(fac))["2022":]; fc = pd.DataFrame((g - c).T, P.idx, list(fac))["2022":]; W = f.apply(w); X = w(x); r = pd.DataFrame({"corr": W.corrwith(X), "free sr": f.mean() / f.std() * 365**.5, "net sr": fc.mean() / fc.std() * 365**.5}).round(2); print(r.reindex(r["corr"].abs().sort_values(ascending=False).index).head(12).to_string())
Q = np.column_stack([np.ones(len(X)), W.reindex(X.index).fillna(0)]); b, *_ = np.linalg.lstsq(Q, X, rcond=None); e = X - Q[:, 1:] @ b[1:]; print("alpha a week after all these factors, held free of cost and known in hindsight:", round(e.mean() * 5200, 1), "% a year, t", round(e.mean() / e.std() * len(e)**.5, 2), "R2", round(1 - e.var() / X.var(), 2))
for p in sorted(ME.parent.glob("*/returns_*.csv")):
    if p.parent == ME or "review" in str(p): continue
    try: d = pd.read_csv(p); s = pd.Series(pd.to_numeric(d.iloc[:, 1]).to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True, format="mixed").dt.tz_localize(None).dt.normalize()); q = pd.concat([w(s), X], axis=1, join="inner").dropna(); v = q.corr().iloc[0, 1]
    except Exception as z: print(p.name, z); continue
    if len(q) > 50 and abs(v) > .25: print("round 20", p.parent.name, p.name, round(v, 2), len(q))
