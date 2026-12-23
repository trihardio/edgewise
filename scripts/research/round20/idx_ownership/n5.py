"""Which stocks carry the first sessions of a quarter? Top fifth by several measures known at the last close of the quarter, bought at the next open, net of 0.4% fees and one tick a side."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); t = lambda s: s.mean() / s.std() * len(s) ** .5; R = []; ev = {}
for era, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010-12", "2020-01-05"), ("new", panel.load(["O", "C", "close", "adj", "traded", "lock_up", "val20", "value"]), 5e9, "2020-03", "2027")):
    days = m["C"].index; C = m["C"].ffill(limit=5); O = m["O"].where(m["O"].notna(), m["C"]); u = (m["val20"] >= mv) & m["traded"] & (m["close"] >= 100); tk = pd.DataFrame(lib.tick(m["close"].values), days, O.columns) / m["close"]
    lid = ksig.at(W["LID"], days).reindex(columns=O.columns); fs = ksig.at(W["F"], days).reindex(columns=O.columns); r1 = C.pct_change(); rk = lambda q: q.rank(pct=True)
    last = [days[days <= q][-1] for q in pd.date_range(a, b, freq="BQE") if q < days[-1]]
    for hi in (10, 15):
        v = {}
        for d in last:
            i = days.get_loc(d); s, e = i + 1, i + hi + 1
            if e >= len(days) or i < 130: continue
            uu = u.iloc[i] & ~m["lock_up"].iloc[s]; r = (O.iloc[e] / O.iloc[s] - 1).clip(-.6, 1.5).where(uu) - .004 - 2 * tk.iloc[i]; L = lid[lid.index <= d].iloc[-1]; F = fs[fs.index <= d].iloc[-1]
            mo = C.iloc[i] / C.iloc[i - 120] - 1; l10 = -(C.iloc[i] / C.iloc[i - 10] - 1); vol = r1.iloc[i - 60:i + 1].std(); liq = m["val20"].iloc[i]; g = lambda q: r.where(rk(q.where(uu)) > .8).mean(); o = {}
            o["all"] = r.mean(); o["retail"] = g(L); o["foreign"] = g(F); o["liquid"] = g(liq); o["mom"] = g(mo); o["loser10"] = g(l10); o["vol"] = g(vol); o["retail+loser"] = g(rk(L.where(uu)) + rk(l10.where(uu))); o["retail+mom"] = g(rk(L.where(uu)) + rk(mo.where(uu))); o["liquid+mom"] = g(rk(liq.where(uu)) + rk(mo.where(uu))); o["liquid+retail"] = g(rk(liq.where(uu)) + rk(L.where(uu))); o["liquid+loser"] = g(rk(liq.where(uu)) + rk(l10.where(uu))); v[d] = o
        x = pd.DataFrame(v).T * 100; ev[era, hi] = x
        for c in x: R.append((c, hi, era, len(x), x[c].mean(), t(x[c]), (x[c] > 0).mean())); lib.log("event", f"n5 {era} {c} first {hi}", "quarter start, net", f"{x[c].mean():.2f}% t {t(x[c]):.1f}")
d = pd.DataFrame(R, columns=["what", "hold", "era", "n", "net", "t", "pos"]).pivot(index=["what", "hold"], columns="era", values=["net", "t", "pos"]); d.columns = [f"{a}_{b}" for a, b in d.columns]; print(d.round(2).to_string())
for k in ("liquid", "mom", "liquid+retail"): z = pd.concat([ev["old", 15][k], ev["new", 15][k]]); print(k, z.groupby((z.index + pd.Timedelta(days=5)).year).sum().round(0).astype(int).to_dict())
