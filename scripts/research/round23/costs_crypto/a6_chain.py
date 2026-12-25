"""THE CHAIN. Each January the form (186) with the best score on the OTHER books, earlier years only, then traded in this book. Score = rho x h x gross Sharpe - cost / swing, averaged over h = 1 and 1/2 and over the books, in points at each book's swing. Also: size chosen inside the 'own' family only; and fixed own 0.075."""
from acc import *
VOTE = ["flow_list", "machine", "ml", "picker", "miner", "lean_two", "gate"]; SHOW = VOTE + ["lean_list", "lean_all"]; KIN = [{"lean_two", "lean_list", "lean_all"}, {"flow_list", "machine"}]
D = {b: np.load(ME / f"data/a5_{b}.npz", allow_pickle=True) for b in SHOW}; N = list(D["ml"]["N"]); L0, U0 = N.index("live"), N.index("none"); DA = {b: pd.DatetimeIndex(D[b]["d"]) for b in SHOW}; GG = {b: D[b]["G"] for b in SHOW}; CC = {b: D[b]["C"] for b in SHOW}
def score(b, end):
    m = np.asarray(DA[b] < end)
    if m.sum() < 180: return None
    G, C = GG[b][:, m], CC[b][:, m]; v = G.std(1) * 365 ** .5; g = G - G.mean(1, keepdims=True); rho = g @ g[U0] / np.sqrt((g ** 2).sum(1) * (g[U0] ** 2).sum()); srg = max(G[U0].mean() * 365 / v[U0], 0); s = rho * srg * .75 - C.mean(1) * 365 / v; return 100 * (s - s[L0]) * v[L0]
S = {y: {b: score(b, pd.Timestamp(f"{y}-01-01")) for b in VOTE} for y in range(2023, 2027)}; rows = []; sub = [i for i, n in enumerate(N) if n.startswith("own") and n.endswith("E")]; X = {}
for b in SHOW:
    kin = next((k for k in KIN if b in k), {b})
    for how, pool in (("any form", range(len(N))), ("own, size chosen", sub), ("own 0.075", [N.index("own|3|E")])):
        ys = [y for y in range(2023, 2027) if (DA[b].year == y).any()]; pk = []; out = {1: [], 2: []}; old = {1: [], 2: []}
        for y in ys:
            z = [S[y][v] for v in VOTE if v not in kin and S[y][v] is not None]; a = np.mean(z, 0); i = max(pool, key=lambda q: a[q]); pk.append(N[i]); m = np.asarray(DA[b].year == y)
            for k in (1, 2): out[k].append(pd.Series(GG[b][i, m] - k * CC[b][i, m], DA[b][m])); old[k].append(pd.Series(GG[b][L0, m] - k * CC[b][L0, m], DA[b][m]))
        for k in (1, 2):
            x, v = pd.concat(out[k]), pd.concat(old[k]); g = gain(x, v); s, s0 = st(x), st(v); d = x * v.std() / x.std() - v; X[how, k, b] = d; rows.append(dict(how=how, book=b, k=k, old=s0["y"], osr=s0["sr"], odd=s0["dd"], new=s["y"], sr=s["sr"], dd=s["dd"], gain=g[0], t=g[1], years=" ".join(f"{str(y)[2:]}:{36500 * a.mean():+.0f}" for y, a in d.groupby(d.index.year))))
        if how != "own 0.075": print(b, how, pk)
R = pd.DataFrame(rows); R.to_csv(ME / "data/a6.csv", index=False)
for how in ("any form", "own, size chosen", "own 0.075"): print("\n", how); print(R[R.how == how].drop(columns="how").sort_values(["k", "book"]).round(2).to_string(index=False)) if how != "own 0.075" else print(R[R.how == how].groupby("k")[["gain", "t"]].mean().round(2))
for how in ("any form", "own, size chosen", "own 0.075"):
    for k in (1, 2):
        g = pd.DataFrame({b: X[how, k, b] for b in VOTE}).mean(axis=1); print(f"{how}, {k}x: seven books side by side {36500 * g.mean():+.2f} a year at each book's old swings, t {g.mean() / g.std() * len(g) ** .5:.1f} |", " ".join(f"{y}:{36500 * a.mean():+.1f}" for y, a in g.groupby(g.index.year)))
