"""Improving the plain-average score: more model kinds, smoother scores, cost-aware scores, staying power. Median single account over five starting days, 2011-26."""
from bk import *; from model import px; from grid import scores
p = px(); L = pd.read_parquet(D / "long.parquet", columns=["i", "j", "smooth"]); a, b = p["idx"].searchsorted(pd.Timestamp("2010-01-01")), len(p["idx"]); G = gates(p); S = scores(p, L); W = lambda n: pct(wide(p, L, np.load(D / f"pred_{n}.npy"))); av = lambda *k: sum(k) / len(k)
q = {n: av(W(f"{n}_r60"), W(f"{n}_x60"), W(f"{n}_tr")) for n in ("mlp", "et", "lgbplain", "ridge", "lgb")}; S |= {"k_" + n: v for n, v in q.items()}; S["mega"] = av(*q.values(), S["all"]); S["megasm"] = .75 * S["mega"] + .25 * S["smooth"]
ew = lambda x, n: np.where(np.isfinite(x), pd.DataFrame(x).ewm(span=n, min_periods=1, ignore_na=True).mean().to_numpy("float32"), np.nan)
for n in ("all", "mega", "megasm"): S[n + "_ew20"] = ew(S[n], 20); S[n + "_tick"] = np.where(p["tick"] < .01, S[n], np.nan); S[n + "_ew_tick"] = np.where(p["tick"] < .01, S[n + "_ew20"], np.nan); S[n + "_2bn"] = np.where(p["v20"] >= 3e9, S[n], np.nan)
out = []
for s in ["all", "allsm"] + [k for k in S if k.startswith(("k_", "mega", "all_"))]:
    for nm, kw, of in (("month", dict(every=20, keep=2.5), range(0, 20, 4)), ("week4 br40", dict(every=5, keep=4., gate=G["br40"]), range(5)), ("N5 month", dict(every=20, keep=2.5, N=5), range(0, 20, 4))):
        rs = [[r[r.index.year >= 2011] for r in (sim(p, S[s], a, b, off=o, k=k, **kw) for o in of)] for k in (1., 2.)]; m = np.array([met(r) for r in rs[0]]); m2 = np.array([met(r) for r in rs[1]]); A = pd.concat(rs[0], axis=1).mean(axis=1); out.append((s, nm, *np.median(m, 0), m[:, 0].min(), np.median(m2[:, 0]), np.median([met(r[~r.index.year.isin([2021, 2025])])[0] for r in rs[0]]), " ".join(str(v) for v in years(A).values())))
o = pd.DataFrame(out, columns="score book cagr sharpe dd worst x2 ex years".split()); o.to_csv(ME / "out/t5.csv", index=False); print(o.round(2).to_string(index=False))
