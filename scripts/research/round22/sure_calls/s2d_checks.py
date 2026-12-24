"""Checks of the After-a-Scare book: the same signal at random other dates, a day late, 8 against 16 and 30% borrow, half the size, a long SVXY instead of a short UVXY, slices won and lost, green days, and one shock at full size."""
from s2c_scare import *

if __name__ == "__main__":
    v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index()
    v["Date"] = pd.to_datetime(v.Date)
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf"])
    q.index = pd.to_datetime(q.index)
    P = {f: v[v.t == f].set_index("Date")["Adj Close"].dropna() for f in ("UVXY", "SVXY")}
    ix = P["UVXY"].index.intersection(q.index)
    q = q.loc[ix]
    rf = q.rf.fillna(0).to_numpy()
    p = P["UVXY"].reindex(ix).to_numpy()
    b = pd.Series(rf, ix)

    def st(x, a="2012"):
        x = pd.Series(x, ix)[a:]
        c = (1 + x).cumprod()
        y = (1 + x).groupby(x.index.year).prod() - 1
        return 100 * (c.iloc[-1] ** (252 / len(x)) - 1), (x - b.reindex(x.index)).mean() / x.std() * 252 ** .5, 100 * (c / c.cummax() - 1).min(), 100 * y.min()

    V = [(nm, h) for nm in ("VIX over 25", "VIX over 20, curve normal") for h in (63, 126, 252)]
    sg = {nm: SIG[nm](q).fillna(False).to_numpy() for nm in SIG}
    avg = lambda **k: np.mean([book(k.get("px", p), sg[nm], h, rf, **{a: z for a, z in k.items() if a != "px"})[0] for nm, h in V], 0)
    show_ = lambda nm, x: print(nm.ljust(34), "%.1f%% a year, Sharpe over bills %.2f, fall %.1f, worst year %.1f" % st(x), flush=True)
    show_("average of the 6 UVXY versions", avg())
    show_("a day late", avg(lag=2))
    show_("a week late", avg(lag=6))
    show_("borrow 16%", avg(fee=.16))
    show_("borrow 30%", avg(fee=.30))
    show_("costs 0.5% a side", avg(cost=.005))
    show_("half the size", avg(gross=.25))
    s = P["SVXY"].reindex(ix).ffill().bfill().to_numpy()                              # long SVXY = a short of negative size
    for g in (.5, 1.):
        show_(f"long SVXY instead, allowance {g:.0%}", avg(px=s, fee=0., gross=-g))
    rng = np.random.default_rng(7)
    N = []
    for _ in range(60):
        k = int(rng.integers(126, len(ix) - 126))
        N.append(st(np.mean([book(p, np.roll(sg[nm], k), h, rf)[0] for nm, h in V], 0)))
    N = np.array(N)
    me = st(avg())
    print("same signal moved to a random date, 60 times: a year mean %.1f best %.1f; Sharpe mean %.2f best %.2f, as good as ours %d; fall mean %.0f; went under in one day or lost half: %d" % (N[:, 0].mean(), N[:, 0].max(), N[:, 1].mean(), N[:, 1].max(), (N[:, 1] >= me[1]).sum(), N[:, 2].mean(), (N[:, 2] < -50).sum()))
    print("\nslices: sold at the next close, bought back later, after costs and 8% borrow")
    for nm in SIG:
        for h in (63, 126, 252):
            t = np.flatnonzero(sg[nm][:-1]) + 1
            t = t[(t + h < len(p)) & (ix[t] >= "2012")]
            g = 1 - p[t + h] / p[t]
            path = np.array([p[a:a + h].mean() / p[a] for a in t])
            net = g - .001 * (1 + p[t + h] / p[t]) - .08 * h / 252 * path
            top = np.array([p[a:a + h + 1].max() / p[a] - 1 for a in t])
            lo, B = low(g > 0, t // h)
            y = pd.Series(g > 0).groupby(ix[t].year).mean()
            print(f"  {nm:26} {h:3}: slices {len(t):4}, lower {100 * (g > 0).mean():.1f}% (blocks {B}, bound {100 * lo:.0f}, worst year {y.idxmin()} {100 * y.min():.0f}), made money {100 * (net > 0).mean():.1f}%, average {100 * net.mean():+.1f}%, when wrong {100 * net[net <= 0].mean():.1f}%, worst {100 * net.min():.0f}%, highest point on the way {100 * top.max():.0f}%")
    c = pd.read_csv(DATA / "returns_after_a_scare.csv", index_col=0, parse_dates=True).ret
    for nm, f in (("days", None), ("weeks", "W"), ("months", "ME"), ("quarters", "QE")):
        r = c if f is None else (1 + c).resample(f).prod() - 1
        m = r - (b.reindex(c.index) if f is None else (1 + b.reindex(c.index)).resample(f).prod() - 1)
        print(f"chain {nm}: up {100 * (r > 0).mean():.0f}%, over bills {100 * (m > 1e-9).mean():.0f}%, worst {100 * r.min():.1f}% on {str(r.idxmin())[:10]}")
    print("chain without its best year %.1f%% a year" % (100 * ((1 + c[c.index.year != 2021]).prod() ** (252 / (c.index.year != 2021).sum()) - 1)))
    for nm, h in V:
        x, big = book(p, sg[nm], h, rf)
        print(f"  {nm} {h}: largest size {100 * big:.0f}% of the account; UVXY up 65% in a day then costs {65 * big:.0f}%, up 192% (value of 5 February 2018) {192 * big:.0f}%")
    z = pd.Series(sg["VIX over 25"] | sg["VIX over 20, curve normal"], ix)["2012":]
    d = np.flatnonzero(z.to_numpy())
    st_ = d[np.r_[True, np.diff(d) > 63]]
    print("separate scares since 2012 (63 quiet sessions between):", len(st_), [str(z.index[i].date()) for i in st_])
    print("today", str(ix[-1].date()), "VIX", q.VIX.iloc[-1], "VIX3M", q.VIX3M.iloc[-1], {k: bool(sg[k][-1]) for k in SIG})
