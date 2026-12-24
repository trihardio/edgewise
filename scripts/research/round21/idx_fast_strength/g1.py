"""Neural Three and its neighbours, buying only names that are also fast (20-session rank) and closed up on the check day. Every weekday, several scores and sizes, random filters of the same odds."""
from fs import *; import itertools
r1 = np.nan_to_num(lagk(1)); fin = np.isfinite(m("C")); p20 = prank(lagk(20), fin); ex = lambda r: (r - bl.reindex(r.index)).mean() / r.std() * 15.59; H4 = (("2011", "2015"), ("2016", "2019"), ("2020", "2022"), ("2023", "2026"))
def go(sc, K, off, v, keep=4., gate=.4, **k):
    s = neural(sc, K, keep, gate, 5, off); s = s if v is None else {**s, "score": np.where(v, s["score"], np.nan).astype("float32")}; return run([s], rate=KW["rate"], **k)["2011":]
V = {"as it is": None, "fast >.6": p20 > .6, "fast >.7": p20 > .7, "fast >.8": p20 > .8, "fast >.9": p20 > .9, "up day": r1 > 0, "fast >.7, up": (p20 > .7) & (r1 > 0), "fast >.8, up": (p20 > .8) & (r1 > 0), "fast >.9, up": (p20 > .9) & (r1 > 0)}
if __name__ == "__main__":
    n = 0; X = {}
    for sc, K in itertools.product(("netm", "netsm"), (3, 5, 10)):
        b = [go(sc, K, o, None) for o in range(5)]
        for k, v in V.items():
            q = b if v is None else [go(sc, K, o, v) for o in range(5)]; n += 5; X[sc, K, k] = q; d = [ex(a) - ex(c) for a, c in zip(q, b)]
            print(f"{sc:5s} {K:2d} {k:13s} a year {np.mean([cagr(x) for x in q]):5.1f}% Sharpe {np.mean([ex(x) for x in q]):.2f} fall {np.mean([dd(x) for x in q]):.0f}% | gain {np.mean(d):+.2f}, weekdays better {sum(x > 0 for x in d)}/5 | periods " + " ".join(f"{np.mean([ex(a[s:e]) - ex(c[s:e]) for a, c in zip(q, b)]):+.2f}" for s, e in H4), flush=True)
    log("g1", n, "neural books with a fast filter and an up day, five weekdays")
    base = [ex(go("netsm", 3, o, None)) for o in range(5)]; act = np.mean([ex(x) for x in X["netsm", 3, "fast >.8, up"]]) - np.mean(base); rk = (pd.DataFrame(m("netsm")).rank(axis=1, ascending=False).to_numpy() <= 3)[at("2011-01-01"):]; share = (V["fast >.8, up"][at("2011-01-01"):] & rk).sum() / rk.sum(); z = []
    for s in range(25): g = np.random.default_rng(s); v = g.random((T, N)) < share; z.append(np.mean([ex(go("netsm", 3, o, v)) for o in range(5)]) - np.mean(base))
    print(f"netsm 3, fast and up: gain {act:+.2f}, passes {share:.2f} of the best three; random filters of the same odds: mean {np.mean(z):+.2f} sd {np.std(z):.2f} best {max(z):+.2f}")
