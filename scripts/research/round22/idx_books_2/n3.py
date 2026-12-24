"""Neural Three buying only names that are fast and closed up: all five start days, a yearly choice of the filter, random filters of the same odds. n3.py old|new"""
from eng import *
w = sys.argv[1] if len(sys.argv) > 1 else "new"; s = D(w); pool = np.array(s.g("pool")); smp = np.array(s.a["smp"]); net = np.where(pool, s.g("net"), np.nan); F = np.asarray(s.a["F"], "float64"); C = np.asarray(s.a["C"])
r1 = np.zeros_like(F); r1[1:] = F[1:] / F[:-1] - 1; r20 = np.full_like(F, np.nan); r20[20:] = F[20:] / F[:-20] - 1; fin = np.isfinite(C); p20 = pd.DataFrame(np.where(fin, r20, np.nan)).rank(axis=1, pct=True).to_numpy("float32"); p20 = np.nan_to_num(p20)
SC = {"net+strength": .75 * net + .25 * smp, "net": net}
def books(sc, rk, m, K=3, keep=12, cx=1., veto=None):
    tp = order(np.where((rk > 0) & (rk <= keep) & (m if m is not None else True), sc, np.nan), pool, K); return [s.weekly(rk, tp, K, keep, off=p, cx=cx, veto=veto)["ret"] for p in range(5)]
FL = {"none": None} | {f"fast>{a}": p20 > a for a in (.5, .6, .7, .8, .9)} | {"up": r1 > 0} | {f"fast>{a} up": (p20 > a) & (r1 > 0) for a in (.5, .6, .7, .8, .9)}
if __name__ == "__main__":
    sh = lambda r, a="2011", b="2026": (r[a:b] - pd.Series(s.rate, s.days)[a:b]).mean() / r[a:b].std() * 243 ** .5
    for (sn, sc), (K, keep) in itertools.product(SC.items(), ((3, 12), (3, 6), (5, 20), (10, 40))):
        rk = ranks(sc, np.isfinite(sc)); B = {k: books(sc, rk, m, K, keep) for k, m in FL.items()}; b = B["none"]
        for k in FL: d_ = [sh(x) - sh(y) for x, y in zip(B[k], b)]; five = sum(B[k]) / 5; print(f"{w} {sn[:4]} {K}/{keep} {k:12s} one day: {np.mean([st(x)['cagr'] for x in B[k]]):.1f}% Sh {np.mean([sh(x) for x in B[k]]):.2f} | gain {np.mean(d_):+.2f}, days better {sum(x > 0 for x in d_)}/5 | by period " + " ".join(f"{np.mean([sh(x, a, z) - sh(y, a, z) for x, y in zip(B[k], b)]):+.2f}" for a, z in (("2011", "2015"), ("2016", "2019"), ("2020", "2022"), ("2023", "2026"))) + f" | five days in one book {st(five)['cagr']:.1f}% Sh {sh(five):.2f} DD {st(five)['dd']:.0f}")
        # yearly choice on the mean of the five start days
        ch, p = [[] for _ in range(5)], []
        for Y in range(2013, 2027):
            k = max(FL, key=lambda k: np.mean([sh(x, "2011", str(Y - 1)) for x in B[k]])); p.append(k)
            for q in range(5): ch[q].append(B[k][q][str(Y)])
        ch = [pd.concat(x) for x in ch]; b2 = [x["2013":] for x in b]; print(f"  CHOSEN each January {w} {sn[:4]} {K}/{keep}: gain {np.mean([sh(x, '2013') - sh(y, '2013') for x, y in zip(ch, b2)]):+.2f}, days better {sum(sh(x, '2013') > sh(y, '2013') for x, y in zip(ch, b2))}/5; five days in one book {st(sum(ch) / 5, None, '2013')['cagr']:.1f}% Sh {sh(sum(ch) / 5, '2013'):.2f} DD {st(sum(ch) / 5, None, '2013')['dd']:.0f} against {st(sum(b2) / 5, None, '2013')['cagr']:.1f}% {sh(sum(b2) / 5, '2013'):.2f} {st(sum(b2) / 5, None, '2013')['dd']:.0f} | {p}")
        if (K, keep) == (3, 12):
            top3 = (rk > 0) & (rk <= 3); rng = np.random.default_rng(0)
            for k in ("fast>0.6", "fast>0.7 up", "fast>0.8 up"):
                share = float(FL[k][top3].mean()); z = [np.mean([sh(x) - sh(y) for x, y in zip(books(sc, rk, rng.random(F.shape) < share, K, keep), b)]) for _ in range(15)]; print(f"  random filter passing {share:.2f} as {k}: gain {np.mean(z):+.2f} sd {np.std(z):.2f} best {max(z):+.2f}", flush=True)
