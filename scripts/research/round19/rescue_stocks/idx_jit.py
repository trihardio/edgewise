"""Path luck: the same yearly picks with a random fifth of the signals missed (a bot that sleeps, a full slot, a refused order), 60 draws."""
from idx_final import *
P = {int(k): v for k, v in json.load(open(HERE / "data/fin_picks.json")).items()}; use = sorted(set(sum(P.values(), []))); ys = range(2023, 2027) if OFF else range(2008, 2027)
if OFF: use = sorted(set(sum((P[y] for y in ys), [])))
out = {}
for p in ("weak", "random_trend", "random"):
    base = pools[p]; rs = []
    for s in range(60 if p == "weak" else 20):
        pools[p] = base & (np.random.default_rng(s).random(len(base)) > .2); R = grid(p, cols=use, start="2022-12-01" if OFF else "2003-01-01"); Y = R.index.year
        rs.append(pd.concat([(lambda w: w / w.shift(1, fill_value=1.) - 1)((1 + R.loc[Y == y, P[y]]).cumprod().mean(axis=1)) for y in ys]))
    a = pd.DataFrame([st(r) for r in rs]); yy = pd.DataFrame([(1 + r).groupby(r.index.year).prod() - 1 for r in rs]) * 100; out[p] = pd.concat(rs, axis=1)
    print(p, OFF or "yahoo", "CAGR 5/50/95%", a.cagr.quantile([.05, .5, .95]).round(1).tolist(), "sharpe", a.sh.quantile([.05, .5, .95]).round(2).tolist(), "dd", a.dd.quantile([.05, .5, .95]).round(0).tolist(), "\n  median year", yy.median().round(0).astype(int).to_dict())
    if p == "weak":
        m = pd.concat(rs, axis=1).mean(axis=1); print("  mean of all draws", fmt(m)); m.rename("ret").rename_axis("date").to_csv(HERE / f"data/jit{OFF}.csv")
