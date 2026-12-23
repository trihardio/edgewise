from msci_book import *
p = load("2007-01-02"); e = events(); print("events by year", e.groupby([e.effective.dt.year, "flow"]).size().unstack().T.to_string())
for which in ("all", "std"):
    for vmin in (1e9, 5e9, 2e10):
        for h in (1, 2, 3, 5, 10, 20):
            r, t = book(p, e, vmin, which, h); s = stats(r); g = t.groupby("f").ret.mean(); y = 100 * r.groupby(r.index.year).sum()
            print(f"{which} v{vmin / 1e9:.0f} h{h:<2} n{len(t)} rev{len(g)} avg {100 * t.ret.mean():+.1f} med {100 * t.ret.median():+.1f} win {100 * (t.ret > 0).mean():.0f} t{g.mean() / g.std() * len(g) ** .5:+.1f} | {s['cagr']:.1f}%/y S{s['sharpe']:.2f} dd{s['dd']:.0f} |", " ".join(f"{str(a)[2:]}:{b:+.0f}" for a, b in y.items()), flush=True)
log("c5_grid", 36, "MSCI deletion book grid, 2007-2026")
