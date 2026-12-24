"""Is it the index or just beaten-up stocks? Each company thrown out against the five members with the nearest one-year return on the same day; and the 1,000 draws of random members."""
from drop import *
X = np.cumprod(1 + np.nan_to_num(R), 0); rows = []; rng = np.random.default_rng(22); G = {}
for r in ev[ev.kind != "annual"].itertuples():
    if r.e >= T - 20 or r.e < 252: continue
    l = leg(r.t, r.n, r.e)
    if l is None or r.n < 0: continue
    y1 = X[r.e - 1] / X[r.e - 251] - 1; ok = M[r.e] & np.isfinite(P[r.e - 251]) & np.isfinite(P[r.e - 1]) & (np.arange(K) != r.n); i = np.flatnonzero(ok); near = i[np.argsort(np.abs(y1[i] - y1[r.n]))[:5]]
    def f(n, h): return exc((np.nan_to_num(ON[r.e:r.e + 251, n]), np.nan_to_num(ID[r.e:r.e + 251, n])), r.e, h)
    a = [f(n, 125) for n in near]; G[r.Index] = [f(n, 125) for n in i]; rows.append((r.eff, r.t, y1[r.n], exc(l, r.e, 125), np.mean(a), exc(l, r.e, 20), np.mean([f(n, 20) for n in near])))
f = pd.DataFrame(rows, columns="eff t y1 out same out20 same20".split()); f["d"] = f.out - f.same; f["d20"] = f.out20 - f.same20; g = f.groupby("eff")[["out", "same", "d", "out20", "same20", "d20"]].mean(); print("\nMATCH"); print(len(f), "names", len(g), "dates; one-year return before", f"{100*f.y1.median():.0f}% (median)")
for k in g: print(k, f"{100*g[k].mean():+.1f}% t{g[k].mean()/g[k].std()*len(g)**.5:.1f} median {100*g[k].median():+.1f}%")
dr = np.array([np.mean([rng.choice(v) for v in G.values()]) for _ in range(1000)]); print("random members, same days: mean", f"{100*dr.mean():+.1f}% 99th {100*np.quantile(dr,.99):+.1f}% best {100*dr.max():+.1f}% | real names {100*f.out.mean():+.1f}%")
b = f[(f.eff < "2026")]; print("before 2026: out", f"{100*b.out.mean():+.1f}% same {100*b.same.mean():+.1f}% diff t {b.groupby('eff').d.mean().mean()/b.groupby('eff').d.mean().std()*b.eff.nunique()**.5:.1f}")
