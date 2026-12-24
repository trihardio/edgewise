"""Fresh ground for After a Scare: (1) 2006 to 2011, before UVXY existed, with a fund rebuilt from the front VIX futures (Cboe files of round 21), so that 2008 is in; (2) LVO.MI, Europe's VSTOXX fund, from 2013.
Same six versions, same size, same costs. Nothing is chosen here."""
from s2c_scare import *

V = [(nm, h) for nm in ("VIX over 25", "VIX over 20, curve normal") for h in (63, 126, 252)]

if __name__ == "__main__":
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf", "vx", "vx_on"])
    q.index = pd.to_datetime(q.index)
    v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index()
    v["Date"] = pd.to_datetime(v.Date)
    W = {f: v[v.t == f].set_index("Date")["Adj Close"].dropna() for f in ("VIXY", "UVXY", "LVO.MI")}
    r = W["VIXY"].pct_change()
    print("rebuilt fund against VIXY since 2011: correlation %.3f" % q.vx.corr(r), "| sum of returns a year: rebuilt %.1f%%, VIXY %.1f%%" % (100 * 252 * q.vx["2011-02":].mean(), 100 * 252 * r["2011-02":].mean()), "| first day", q.vx.first_valid_index().date())

    def go(nm, p, q, a, b):
        rf = q.rf.fillna(0).to_numpy()
        ix = q.index
        sg = {k: SIG[k](q).fillna(False).to_numpy() for k in SIG}
        X = {f"{k}, {h}": book(p, sg[k], h, rf) for k, h in V}
        x = pd.Series(np.mean([y[0] for y in X.values()], 0), ix)[a:b]
        bl = pd.Series(rf, ix).reindex(x.index)
        c = (1 + x).cumprod()
        y = (1 + x).groupby(x.index.year).prod() - 1
        print(f"\n{nm}: average of six {100 * (c.iloc[-1] ** (252 / len(x)) - 1):.1f}% a year (bills {100 * 252 * bl.mean():.1f}), Sharpe over bills {(x - bl).mean() / x.std() * 252 ** .5:.2f}, fall {100 * (c / c.cummax() - 1).min():.1f} | " + " ".join(f"{i}:{100 * k:.1f}" for i, k in y.items()))
        for k, (z, big) in X.items():
            z = pd.Series(z, ix)[a:b]
            c = (1 + z).cumprod()
            print(f"   {k:32} {100 * (c.iloc[-1] ** (252 / len(z)) - 1):5.1f}% a year, fall {100 * (c / c.cummax() - 1).min():6.1f}, largest size {100 * big:.0f}%")
        for k in ("VIX over 25", "VIX over 20, curve normal"):
            for h in (63, 126, 252):
                t = np.flatnonzero(sg[k][:-1]) + 1
                t = t[(t + h < len(p)) & (ix[t] >= a) & (ix[t] <= b)]
                if len(t):
                    g = 1 - p[t + h] / p[t]
                    print(f"   slices {k}, {h}: {len(t)}, lower {100 * (g > 0).mean():.1f}%, average {100 * g.mean():+.0f}%, worst {100 * g.min():.0f}%, highest point {100 * max(p[i:i + h + 1].max() / p[i] - 1 for i in t):.0f}%")

    z = q[q.vx.notna()]
    for lev in (1.5, 2.):
        p = np.cumprod(1 + np.maximum(lev * z.vx.to_numpy(), -.95) - .0095 / 252)
        go(f"rebuilt {lev}x fund, 2006 to 4 October 2011", p, z, "2006-07", "2011-10-03")
    p = np.cumprod(1 + np.maximum(1.5 * z.vx.to_numpy(), -.95) - .0095 / 252)
    go("rebuilt 1.5x fund, 2006 to today", p, z, "2006-07", "2026-12-21")
    l = W["LVO.MI"]
    k = q.reindex(l.index).ffill(limit=4)
    go("LVO.MI, Europe", l.to_numpy(), k, "2013-03", "2026-12-21")
