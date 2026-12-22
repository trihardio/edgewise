from sim import *
f = pd.read_parquet(D / "fe.parquet").sort_values("k"); f = f[(f.p >= 2) & ~(f.dv20 < 2e5)]; f["pm"] = f.val30 / f.mc; a = np.flatnonzero(yr == 2012)[0]
B = {"IWM": pd.Series(etf("IWM")[a:], pd.DatetimeIndex(days[a:])), "SPY": pd.Series(etf("SPY")[a:], pd.DatetimeIndex(days[a:]))}
for k, s in B.items(): print(k, stats(s))
M = {"nod3 250k <1b": (f.nod >= 3) & (f.val30 > 25e4) & (f.mc < 1e9), "nod3 pm.5%": (f.nod >= 3) & (f.pm > .005) & (f.mc < 1e9), "nod3 pm.2%": (f.nod >= 3) & (f.pm > .002) & (f.mc < 2e9), "nod2 pm.5%": (f.nod >= 2) & (f.pm > .005) & (f.mc < 1e9), "pm.5%": (f.pm > .005) & (f.mc < 1e9), "pm1%": (f.pm > .01) & (f.mc < 2e9), "nod3 pm.2% fresh": (f.nod >= 3) & (f.pm > .002) & (f.mc < 2e9) & (f.fresh > 250), "all>250k<1b": (f.val30 > 25e4) & (f.mc < 1e9)}
for nm, m in M.items():
    x = cool(f[m]); 
    for h in (3, 5, 10):
        s, tr, ex = sim(x, h, 10, detail=True, a=a); print(f"{nm:18s} h{h:2d} n{len(tr):5d} tr {100 * tr.ret.mean():5.2f}% win {100 * (tr.ret > 0).mean():.0f} expo {ex.mean():.2f}", stats(s), stats(sim(x, h, 10, a=a, mult=2)), "late", stats(sim(x, h, 10, a=a, late=True))["cagr"], flush=True)
