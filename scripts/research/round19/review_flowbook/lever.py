from rv import *
L = lambda k: np.load(S + f"roll_{k}.npy").astype(float)
fixed = voltarget(pd.DataFrame(np.load(S + "avg.npy").astype(float), idx, cols) + pd.read_parquet("data/trend.parquet"))[0].to_numpy()
hi = (P["high"] / P["open"] - 1).to_numpy(); lo = (P["low"] / P["open"] - 1).to_numpy(); t = idx.get_loc(pd.Timestamp("2025-10-10", tz="UTC"))
rng = np.random.default_rng(1)
for nm, W, b in (("rolling v2", L("pick"), 0), ("rolling v2 no trend no layer", L("none"), 0), ("fixed v2", fixed, .002), ("machine", np.load(S + "mach_pick.npy").astype(float), 0), ("machine no trend no layer", np.load(S + "mach_none.npy").astype(float), 0)):
    f = simulate(W, "2022-01-01", band=b); r = f.ret; w = np.nan_to_num(W[t - 1]); y = r.groupby(r.index.year).sum().idxmax()
    print(nm, "| 1x", stats(r)["cagr"], stats(r)["dd"], "| 2x cost", stats(simulate(W, "2022-01-01", band=b, cmult=2).ret)["cagr"], "| without", y, stats(r[r.index.year != y])["cagr"], "| gross mean/max", round(f.gross.mean(), 2), round(f.gross.max(), 2), "| 2025-10-10 day", round(100 * r["2025-10-10"], 1), "all coins at worst price", round(100 * float((w.clip(0) * np.nan_to_num(lo[t]) + w.clip(None, 0) * np.nan_to_num(hi[t])).sum()), 1), "| t", round(r.mean() / r.std() * len(r) ** .5, 1))
    for lv in (2, 3):
        g = simulate(W * lv, "2022-01-01", band=b * lv).ret; h = (r - r.mean() / 2) * lv     # half the edge gone, 20-day blocks, 3 years
        st = rng.integers(0, len(h) - 20, (3000, 55)); p = h.to_numpy()[(st[..., None] + np.arange(20)).reshape(3000, -1)][:, :1095]; e = np.cumprod(1 + p, axis=1)
        dd = (1 - e / np.maximum.accumulate(np.maximum(e, 1), axis=1)).max(axis=1); print("   ", lv, "x: cagr", stats(g)["cagr"], "dd", stats(g)["dd"], "chance of 50%% drawdown at half edge %.1f%%, of ending at half %.1f%%" % (100 * (dd > .5).mean(), 100 * (e[:, -1] < .5).mean()))
