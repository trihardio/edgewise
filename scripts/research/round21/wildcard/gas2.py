from gaslib import *
m = markets(); a = series(m); p = rbob(); print(a.index[0], a.index[-1], "missing prints", a["2026-03-28":].isna().sum(), "futures to", p.index[-1])
a = a["2026-03-25":]; C = {}
for late in (0, 1):
    f = feats(a, p, late); r = [c for c in f if c[0] == "r"]; w = [c for c in f if c[0] == "w"]; ar = ["d1", "d2", "d3", "d7"]
    for n, cols in {"last": ["d1"], "ar": ar, "ar+w": ar + w, "ar+r": ar + r, "all": ar + r + w}.items():
        for lam in (3, 10, 30):
            o = walk(f, cols, lam); C[late, n, lam] = o
        o = C[late, n, 10]; print(late, f"{n:6s} n {len(o)} rmse {((o.y - o.e) ** 2).mean() ** .5:.3f} no-change {(o.y ** 2).mean() ** .5:.3f} same-again {((o.y - f.d1.reindex(o.index)) ** 2).mean() ** .5:.3f} corr {o.y.corr(o.e):.2f} z-sd {((o.y - o.e) / o.s).std():.2f}")
pd.to_pickle(C, D / "data/gas/fc.pkl")
q = pd.read_csv(D / "data/pk/KXAAAGASD.tsv", sep="\t", names=QC); q = q.merge(m[["t", "d", "f", "r", "x"]], on="t"); q["yes"] = (q.r == "yes") * 1.; q["h"] = pd.to_datetime(q.ts, unit="s").dt.hour
q["mid"] = (q.bid + q.ask) / 2; print("quote rows", len(q), "days", q.d.nunique(), "spread by hour"); g = q[(q.mid > .1) & (q.mid < .9)]; print((g.ask - g.bid).groupby(g.h).median().round(3).to_dict())
fee = lambda P: .07 * P * (1 - P)
print("calibration at 16:00 UTC:", q[q.h == 16].assign(b=pd.cut(q.mid, [0, .05, .15, .3, .5, .7, .85, .95, 1])).groupby("b", observed=True).agg(n=("yes", "size"), mid=("mid", "mean"), yes=("yes", "mean")).round(3).to_string())
prev = a.shift(1); T = []
for (late, n, lam), o in C.items():
    if lam != 10: continue
    z = q[q.d.isin(o.index) & q.h.isin([21, 22, 23, 0, 1, 2, 3] if late else [14, 15, 16, 17, 18, 19])].copy(); z["mu"] = prev.reindex(z.d).to_numpy() * 100 + o.e.reindex(z.d).to_numpy(); z["s"] = o.s.reindex(z.d).to_numpy()
    z["P"] = stats.t.sf((z.f * 100 - z.mu) / (z.s * .85), 5)
    for ed in (.03, .06, .1):
        y = z[(z.ask < 1) & (z.ask > 0) & (z.P - z.ask - fee(z.ask) > ed)]; k = z[(z.bid > 0) & (z.bid < 1) & (z.bid - z.P - fee(z.bid) > ed)]
        t = pd.concat([pd.DataFrame({"d": y.d, "h": y.h, "t": y.t, "c": y.ask + fee(y.ask), "pay": y.yes, "vol": y.vol}), pd.DataFrame({"d": k.d, "h": k.h, "t": k.t, "c": 1 - k.bid + fee(k.bid), "pay": 1 - k.yes, "vol": k.vol})])
        if not len(t): continue
        first = t[t.h == (22 if late else 16)]; pl = (first.pay - first.c); day = pl.groupby(first.d).sum() / first.c.groupby(first.d).sum()
        print(late, n, ed, f"bets {len(first)} days {len(day)} mean cents {100 * pl.mean():+.1f} return per $ {pl.sum() / first.c.sum():+.3f} day-t {day.mean() / day.std() * len(day) ** .5:+.1f} | next months", (pl.groupby(first.d.dt.month).sum() / first.c.groupby(first.d.dt.month).sum()).round(2).to_dict())
