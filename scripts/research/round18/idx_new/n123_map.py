"""N1-N3 edge map: exchange flow, trade-size, block and point-in-time fundamental facts. Design to 2024-12-31. Decision every 5 sessions,
return from the NEXT session's close. Excess = over the equal-weight tier. Odd and even calendar quarters apart; t over quarter means."""
from xlib import *
m = load(); f = facts(m); TR, idx = m["TR"], m["TR"].index
q = {k: m[k] for k in ("bid_vol", "offer_vol")}; f["queue"] = ((q["bid_vol"] - q["offer_vol"]) / (q["bid_vol"] + q["offer_vol"])).rolling(5).mean()
print("sessions", len(idx), idx[0].date(), idx[-1].date(), "liq/day", int(m["liq"].sum(axis=1).median()), "1bn+/day", int(m["all"].sum(axis=1).median()), "bull share", round(m["bull"].mean(), 2), "bear", round(m["bear"].mean(), 2))
rows, yr = [], {}; days = np.arange(60, len(idx), 5)
for tier in ("liq", "all"):
    for h in (5, 20, 60):
        fw = 100 * (TR.shift(-1 - h) / TR.shift(-1) - 1); y = fw.where(m[tier]).iloc[days]; y = y[y.notna().sum(axis=1) >= 30]; b = y.mean(axis=1); ex = y.sub(b, axis=0); bull = m["bull"].reindex(y.index)
        rows.append([tier, h, "ALL", "", len(b), 0, b[odd(b.index)].mean(), b[~odd(b.index)].mean(), 0, b.mean(), b[bull].mean(), b[~bull].mean(), 0])
        ry = y.rank(axis=1)
        for n, F in f.items():
            v = F.reindex(y.index).where(y.notna()); v = v[v.notna().sum(axis=1) >= 30]
            if len(v) < 30: continue
            rk = v.rank(axis=1, pct=True); ic = rk.corrwith(ry.reindex(v.index), axis=1).mean()
            for side, p in (("top", rk > .8), ("low", rk <= .2)):
                e = ex.where(p).mean(axis=1).dropna(); a = y.where(p).mean(axis=1).dropna(); o = odd(e.index); B = bull.reindex(e.index)
                rows.append([tier, h, n, side, len(e), ic, e[o].mean(), e[~o].mean(), tq(e), a.mean(), a[B].mean(), a[~B].mean(), np.nanmedian(y.where(p).to_numpy())])
                yr[(tier, h, n, side)] = e.groupby(e.index.year).mean()
T = pd.DataFrame(rows, columns="tier h fact side n ic ex_odd ex_even t abs abs_bull abs_not med".split()).round(3); T.to_csv("out/n123_map.csv", index=False)
pd.DataFrame(yr).T.round(2).to_csv("out/n123_map_year.csv")
T["worst"] = T[["ex_odd", "ex_even"]].min(axis=1); T = T[T.fact != "ALL"]
print(pd.read_csv("out/n123_map.csv").query("fact=='ALL'").round(2).to_string(index=False))
for t in ("liq", "all"):
    for h in (20, 60): print(T[(T.tier == t) & (T.h == h)].sort_values("worst", ascending=False).head(7).drop(columns=["tier"]).round(2).to_string(index=False))
