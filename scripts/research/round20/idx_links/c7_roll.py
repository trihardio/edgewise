"""Rolling chain for the index exit auction: each year takes the version with the best review-level t-value on earlier years (from 2010), then luck checks."""
from msci_book import *
p = load("2007-01-02"); e = events(); idx = p["idx"]; V = {}; yr = idx.year
for w in ("all", "std"):
    for v in (1e9, 5e9, 2e10):
        for h in (1, 2, 3, 5, 10): V[w, v, h] = book(p, e, v, w, h, wcap=.34)
def tv(t, y): g = t[(yr[t.x] < y)].groupby("f").ret.mean(); return g.mean() / g.std() * len(g) ** .5 if len(g) >= 8 else -9
def chain(V, start=2015, pr=False):
    out, pk = [], {}
    for y in range(start, 2027): b = max(V, key=lambda k: tv(V[k][1], y)); pk[y] = b; out.append(V[b][0][yr == y])
    if pr: print("picks", {y: f"{b[0]} {b[1] / 1e9:.0f}bn h{b[2]}" for y, b in pk.items()}, "2027:", max(V, key=lambda k: tv(V[k][1], 2027)))
    return pd.concat(out), pk
r, pk = chain(V, pr=True); s = stats(r); Y = (100 * ((1 + r).groupby(r.index.year).prod() - 1)).round(1); print("CHAIN", s, Y.to_dict()); inv = (r != 0).sum() / len(r); print("days in the market", round(100 * inv, 1), "%"); r.rename("ret").rename_axis("date").to_csv(ME / "returns_index_exit_auction.csv")
T_ = pd.concat([V[pk[y]][1][yr[V[pk[y]][1].f] == y] for y in pk]); g = T_.groupby("f").ret.mean(); print("trades", len(T_), "reviews", len(g), f"avg {100 * T_.ret.mean():+.2f}% win {100 * (T_.ret > 0).mean():.0f} t {g.mean() / g.std() * len(g) ** .5:.1f} without best 3 reviews {100 * g.sort_values()[:-3].mean():+.2f}%")
top = T_.sort_values("ret"); lab = lambda q: f"{idx[q.f].date()} {p['cols'][q.j]} {100 * q.ret:+.0f}%"; print("best", [lab(q) for q in top.tail(12).itertuples()][::-1]); print("worst", [lab(q) for q in top.head(6).itertuples()])
for nm, kw in (("2x cost", dict(k=2.)), ("next open", dict(entry="open")), ("a day late", dict(entry="late")), ("Rp 1bn", dict(cap=1e9)), ("cap 100% a name", dict(wcap=1.))):
    W = {k: book(p, e, k[1], k[0], k[2], **{"wcap": .34, **kw}) for k in set(pk.values())}; q = pd.concat([W[pk[y]][0][yr == y] for y in pk]); print(f"{nm:<16}", {a: round(float(b), 2) for a, b in stats(q).items()}, (100 * q.groupby(q.index.year).sum()).round(1).to_dict())
rng = np.random.default_rng(0); C, v20, U, tr = p["Cf"], p["v20"], p["U"], p["tr"]; pr20 = np.vstack([np.full((15, C.shape[1]), np.nan), C[15:] / C[:-15] - 1]); res = {"twins same close": [], "same names, other month ends": []}
f_by = T_.groupby("f").j.apply(list).to_dict(); mes = pd.Series(np.arange(len(idx)), idx).groupby(idx.to_period("M")).max(); mes = [v for k, v in mes.items() if k.month not in (2, 5, 8, 11)]; H = {f: V[pk[yr[f]]] and pk[yr[f]][2] for f in f_by}
for b in range(200):
    a1, a2 = {}, {}
    for f, js in f_by.items():
        ok = np.where(U[f] & tr[f] & (v20[f - 1] >= 1e9) & np.isfinite(pr20[f]))[0]; ok = ok[~np.isin(ok, js)]; q = []
        for j in js: d = abs(pr20[f, ok] - np.nan_to_num(pr20[f, j])) / .05 + abs(np.log(v20[f - 1, ok] / v20[f - 1, j])); q.append(int(rng.choice(ok[np.argsort(d)[:12]])))
        a1.setdefault(H[f], {})[f] = list(dict.fromkeys(q)); m = int(rng.choice([x for x in mes if abs(x - f) < 70 and x < len(idx) - 12] or [f])); q2 = [j for j in js if tr[m, j] and v20[m - 1, j] > 0]
        if q2: a2.setdefault(H[f], {}).setdefault(m, []).extend(q2)
    for k, a in (("twins same close", a1), ("same names, other month ends", a2)): res[k].append(stats(sum(book(p, None, h=h, wcap=.34, picks={x: list(dict.fromkeys(y)) for x, y in P_.items()})[0] for h, P_ in a.items())[r.index])["cagr"])
for k, v in res.items(): print(f"luck, {k}: median {np.median(v):.2f}% a year, 95th {np.percentile(v, 95):.2f}%, best {max(v):.2f}%")
log("c7_roll", 30, "rolling chain and luck checks of the index exit auction")
