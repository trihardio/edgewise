"""Last look at After a Scare with the cap: the same signals moved to random dates, the number of separate scares, how often slices ended lower with 2008 in, green days, weeks, months of the chain."""
from s2f_cap import *

if __name__ == "__main__":
    q = pd.read_parquet(RS / "round21/index_options/data/panel.parquet", columns=["spx", "VIX", "VIX3M", "rf", "vx"])
    q.index = pd.to_datetime(q.index)
    q = q[q.vx.notna()]
    v = pd.read_parquet(RS / "round21/index_options/data/volpx.parquet").reset_index()
    v["Date"] = pd.to_datetime(v.Date)
    u = v[v.t == "UVXY"].set_index("Date")["Adj Close"].dropna().pct_change()
    r = (np.maximum(1.5 * q.vx, -.95) - .0095 / 252).where(q.index <= "2011-10-04", u.reindex(q.index)).fillna(0)
    p, rf, ix = np.cumprod(1 + r.to_numpy()), q.rf.fillna(0).to_numpy(), q.index
    b = pd.Series(rf, ix)
    S = {nm: f(q).fillna(False).to_numpy() for nm, f in SIG2.items()}
    ok = np.flatnonzero(q.VIX3M.notna().to_numpy())[0]
    sh = lambda x: (x["2009":] - b["2009":]).mean() / x["2009":].std() * 252 ** .5
    ann = lambda x: 100 * ((1 + x["2009":]).prod() ** (252 / len(x["2009":])) - 1)
    combo = lambda k: pd.Series(np.mean([capped(p, np.r_[S[n][:ok], np.roll(S[n][ok:], k)], h, rf, .1) for n in S for h in (63, 126, 252)], 0), ix)
    me = combo(0)
    rng = np.random.default_rng(11)
    N = np.array([(ann(x), sh(x)) for x in (combo(int(rng.integers(252, len(ix) - ok - 252))) for _ in range(60))])
    print("15 versions, cap 10%%, 2009 on: ours %.1f%% a year, Sharpe %.2f | moved to random dates, 60 times: mean %.1f%% and %.2f, best %.1f%% and %.2f, as good as ours %d" % (ann(me), sh(me), *N.mean(0), *N.max(0), (N[:, 1] >= sh(me)).sum()))
    for h in (63, 126, 252):
        for nm in S:
            t = np.flatnonzero(S[nm][:-1]) + 1
            t = t[t + h < len(p)]
            g = 1 - p[t + h] / p[t]
            lo, B = low(g > 0, t // h)
            yy = pd.Series(g > 0).groupby(ix[t].year).mean()
            print(f"{nm:38} {h:3}: {len(t):4} days, UVXY lower {100 * (g > 0).mean():.1f}% (blocks {B}, bound {100 * lo:.0f}, worst year {yy.idxmin()} {100 * yy.min():.0f}%), average {100 * g.mean():+.0f}%, when wrong {100 * g[g <= 0].mean() if (g <= 0).any() else 0:.0f}%, worst {100 * g.min():.0f}%")
    d = np.flatnonzero(S["VIX over 20"] & (ix >= "2006-07"))
    st_ = d[np.r_[True, np.diff(d) > 42]]
    print("separate scares since July 2006 (VIX over 20, 42 quiet sessions between):", len(st_), [str(ix[i].date()) for i in st_])
    c = pd.read_csv(H / "returns_after_a_scare.csv", index_col=0, parse_dates=True).ret
    for nm, f in (("days", None), ("weeks", "W"), ("months", "ME"), ("quarters", "QE"), ("years", "YE")):
        x = c if f is None else (1 + c).resample(f).prod() - 1
        z = c - b.reindex(c.index)
        z = z if f is None else z.resample(f).sum()
        print(f"chain {nm}: up {100 * (x > 0).mean():.0f}%, more than bills {100 * (z > 1e-9).mean():.0f}%, worst {100 * x.min():.2f}% on {str(x.idxmin())[:10]}")
    ex = c[c.index.year != 2020]
    print("without the best year (2020): %.2f%% a year; days with a short open %.0f%%" % (100 * ((1 + ex).prod() ** (252 / len(ex)) - 1), 100 * ((c - b.reindex(c.index)).abs() > 1e-9).mean()))
