"""One rule for all books, chosen each January by the OTHER books only, from earlier years only (1x costs), then traded in this book. Families x sizes from a2 and a3. Dependent books count as one: the lean forms never vote for each other, nor does flow for machine."""
from acc import *
A = pd.concat([pd.read_pickle(p) for p in sorted((ME / "data").glob("a3_*.pkl"))], axis=1); C = pd.concat([pd.read_pickle(p) for p in sorted((ME / "data").glob("a2_*.pkl"))], axis=1); D = {}
for c in A.columns: D[c[0], f"{c[1]} {c[2]} edge" if c[1] != "live" else "live", c[3]] = A[c]
for c in C.columns:
    if c[1] != "live": D[c[0], f"{c[1]} {c[2]} {c[3]}", c[4]] = C[c]
BK = [b for b in ALL if (b, "live", 1) in D]; CF = sorted({k[1] for k in D}); FAMB = [{"lean_two", "lean_list", "lean_all"}, {"flow_list", "machine"}]; print(len(CF), "forms", len(BK), "books"); kin = lambda b: next((f for f in FAMB if b in f), {b})
def q(b, c, k=1): x, v = D[b, c, k].dropna(), D[b, "live", k].dropna(); return x * v.std() / x.std() - v        # equal swings over the whole test: only a scale
G = {(b, c): q(b, c) for b in BK for c in CF}; rows = []; tot = {1: {}, 2: {}}; OUT = {}
for b in BK:
    vote = [v for v in BK if v not in kin(b)]; vote = [v for v in vote if v not in ("lean_list", "lean_all")]; ys = [y for y in range(2023, 2027) if (D[b, "live", 1].dropna().index.year == y).any()]; pk = []; parts = {1: [], 2: []}
    for y in ys:
        s = {c: np.mean([G[v, c][:f"{y - 1}-12-30"].mean() for v in vote if len(G[v, c][:f"{y - 1}-12-30"]) > 180]) for c in CF}; c = max(s, key=s.get); pk.append(c); [parts[k].append(D[b, c, k][str(y)].dropna()) for k in (1, 2)]
    for k in (1, 2):
        x = pd.concat(parts[k]); v = D[b, "live", k][x.index]; g = gain(x, v); s, s0 = st(x), st(v); tot[k][b] = x * v.std() / x.std() - v; OUT[b, k] = x
        rows.append(dict(book=b, cost=k, old=s0["y"], osr=s0["sr"], odd=s0["dd"], new=s["y"], sr=s["sr"], dd=s["dd"], gain=g[0], t=g[1], years=" ".join(f"{str(y)[2:]}:{36500 * a.mean():+.0f}" for y, a in tot[k][b].groupby(tot[k][b].index.year))))
    print(b, pk)
print(pd.DataFrame(rows).sort_values(["cost", "book"]).round(2).to_string(index=False))
for k in (1, 2):
    g = pd.DataFrame({b: tot[k][b] for b in BK if b not in ("lean_list", "lean_all")}).mean(axis=1); print(f"{k}x costs, 7 books side by side: {36500 * g.mean():+.2f} a year, t {g.mean() / g.std() * len(g) ** .5:.1f}")
