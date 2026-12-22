"""The two finalists. `python final.py design` prints the numbers that go in FREEZE.md; `python final.py sealed` is the one read of 2025-01 on."""
import sys, json
from book import *
mode = sys.argv[1]; end = SEAL if mode == "design" else pd.Timestamp("2026-12-12"); start = None if mode == "design" else SEAL
assert mode == "design" or ((HERE / "FREEZE.md").exists() and not (HERE / "out/final_sealed.json").exists()), "sealed window: freeze first, read once"
m = load(end); f = facts(m, end); FIN = {"F1": (["sue", "ep", "roe"], .6), "F2": (["sue", "ep", "dist52"], 1.0)}; out = {}
rd = rebalance_days(m["TR"].index); bench = None
for n, (k, x) in FIN.items():
    s = score(m, f, k, "all"); e, t = run(m, s, expo=x, start=start); e2, _ = run(m, s, expo=x, mult=2.0, start=start); r = e.pct_change().dropna(); a = stats(e, t); a2 = stats(e2)
    y = (1 + r).groupby(r.index.year).prod().sub(1).mul(100).round(1).to_dict(); b, z = m["bull"].reindex(r.index), m["bear"].reindex(r.index); q = r.drop(r.nlargest(10).index)
    R = []; D = [d for d in rd if np.isfinite(s.iloc[d]).sum() >= 45 and (start is None or m["TR"].index[d] >= start)]
    for i in range(60):
        g = np.random.default_rng(i); v = g.normal(size=s.shape[1]); S = pd.DataFrame(np.nan, s.index, s.columns)
        for d in D: v = .87 * v + (1 - .87 ** 2) ** .5 * g.normal(size=len(v)); S.iloc[d] = np.where(np.isfinite(s.iloc[d]), v, np.nan)
        R.append(stats(run(m, S, expo=x, start=start)[0]))
    R = pd.DataFrame(R); names = t.groupby("code").ret.sum().sort_values()
    out[n] = {k: round(float(v), 2) for k, v in a.items()} | dict(cagr2=round(a2["cagr"], 2), sharpe2=round(a2["sharpe"], 2), years=y, ann_bull=round(24500 * r[b].mean(), 1), ann_not=round(24500 * r[~b].mean(), 1), ann_bear=round(24500 * r[z].mean(), 1),
        no10=round(24500 * q.mean(), 1), rand_mean=round(R.cagr.mean(), 1), rand_p95=round(R.cagr.quantile(.95), 1), rand_sh95=round(R.sharpe.quantile(.95), 2), trades=len(t), top=names.tail(3).round(2).to_dict(), worst=names.head(3).round(2).to_dict(), days=len(r))
    e.to_frame("eq").to_parquet(f"cache/{mode}_{n}.parquet"); t.to_csv(f"out/{mode}_{n}_trades.csv", index=False); bench = e.index
for nm, c in (("TIER", tier_curve(m, "all", bench[0])), ("IHSG", m["X"][bench] / m["X"][bench[0]])):
    r = c.pct_change().dropna(); out[nm] = {k: round(float(v), 2) for k, v in stats(c).items()} | dict(years=(1 + r).groupby(r.index.year).prod().sub(1).mul(100).round(1).to_dict(), ann_not=round(24500 * r[~m["bull"].reindex(r.index)].mean(), 1), ann_bear=round(24500 * r[m["bear"].reindex(r.index)].mean(), 1))
json.dump(out, open(f"out/final_{mode}.json", "w"), indent=1, default=str)
for k, v in out.items(): print(k, v)
