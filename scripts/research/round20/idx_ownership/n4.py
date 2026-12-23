"""The turn of the quarter: is it the quarter or any month, the whole market or the stocks retail owns? Both eras, gross and after costs (0.4% fees and one tick a side)."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); t = lambda s: s.mean() / s.std() * len(s) ** .5; R = []; ev = {}
for era, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010-12", "2020-01-05"), ("new", panel.load(["O", "C", "close", "adj", "traded", "lock_up", "val20"]), 5e9, "2020-03", "2027")):
    days = m["C"].index; O = m["O"].where(m["O"].notna(), m["C"]); u = (m["val20"] >= mv) & m["traded"]; tk = pd.DataFrame(lib.tick(m["close"].values), days, O.columns) / m["close"]
    w = ksig.at(W["LID"], days).reindex(columns=O.columns); last = [days[days <= q][-1] for q in pd.date_range(a, b, freq="BME") if q < days[-1]]
    for lo, hi in ((-20, -10), (-10, 0), (-5, 0), (0, 5), (0, 10), (0, 15), (5, 15), (10, 20)):
        v = {}
        for d in last:
            i = days.get_loc(d); s, e = i + lo + 1, i + hi + 1
            if e >= len(days) or s < 130: continue
            g = w[w.index < days[s]]; q = g.iloc[-1].where(u.iloc[s - 1]); r = (O.iloc[e] / O.iloc[s] - 1).clip(-.6, 1.5).where(u.iloc[s - 1]); c = .004 + 2 * tk.iloc[s - 1]
            v[d] = (r.mean(), r.where(q.rank(pct=True) > .8).mean(), (r - c).mean(), (r - c).where(q.rank(pct=True) > .8).mean())
        x = pd.DataFrame(v, index=["mkt", "ret", "mkt_n", "ret_n"]).T * 100; Q = x.index.month % 3 == 0; ev[era, lo, hi] = x
        R.append((f"{lo}..{hi}", era, Q.sum(), x.mkt[Q].mean(), t(x.mkt[Q]), (x.mkt[Q] > 0).mean(), x.mkt[~Q].mean(), t(x.mkt[~Q]), x.ret[Q].mean(), x.ret_n[Q].mean(), t(x.ret_n[Q]), x.mkt_n[Q].mean())); lib.log("event", f"n4 {era} turn {lo}..{hi}", "quarter against other months, market and retail-held fifth", f"q {x.mkt[Q].mean():.1f}% other {x.mkt[~Q].mean():.1f}%")
print(pd.DataFrame(R, columns=["win", "era", "nQ", "mktQ", "tQ", "posQ", "mktOther", "tO", "retailQ", "retailQ_net", "t_net", "mktQ_net"]).round(2).to_string(index=False))
z = pd.concat([ev["old", 0, 10], ev["new", 0, 10]]); print(z.groupby(z.index.month)[["mkt", "ret", "ret_n"]].mean().round(1).T.to_string()); q = z[z.index.month % 3 == 0]; print("retail fifth net by year", q.ret_n.groupby((q.index + pd.Timedelta(days=5)).year).sum().round(1).to_dict())
