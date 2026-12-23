"""Momentum inside ownership groups: does who owns the stock decide whether momentum pays? Top fifth by 120-day return within each half of an ownership measure, next 20 and 60 sessions, both eras."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); R = []
for era, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010-12", "2020-01-03"), ("new", panel.load(["O", "C", "close", "traded", "lock_up", "val20"]), 5e9, "2020-02", "2027")):
    days = m["C"].index; C = m["C"]; u = (m["val20"] >= mv) & m["traded"]; mom = (C / C.shift(120) - 1).where(u)
    F = {k: (lambda f: f.where(u))(lib.fwd(m, k).clip(-.9, 3)) for k in (20, 60)}
    for k in [*ksig.G, "hhi", "dep"]:
        for ch in (0, 1, 6):
            w = W[k] if ch == 0 else W[k] - W[k].shift(ch); z = ksig.at(w, days); z = z[(z.index >= a) & (z.index < b)].reindex(columns=C.columns); z = z.where(u.reindex(z.index)); z = z[z.notna().sum(axis=1) >= 40]
            if len(z) < 20: continue
            h = z.rank(axis=1, pct=True) > .5; mo = mom.reindex(z.index).where(z.notna()); r = mo.rank(axis=1, pct=True); top = r > .8
            for q, f in F.items():
                f = f.reindex(z.index); mk = f.where(z.notna()).mean(axis=1); x1 = f.where(top & h).mean(axis=1) - mk; x0 = f.where(top & ~h).mean(axis=1) - mk; d = (x1 - x0).dropna(); g = d.groupby(np.arange(len(d)) // (q // 20)).mean()
                R.append((k, ch, q, era, len(d), x1.mean() * 100, x0.mean() * 100, g.mean() / g.std() * len(g) ** .5)); lib.log("map", f"n3 {era} mom in {k}.{ch} k{q}", "top fifth momentum, high half against low half", f"{x1.mean()*100:.1f}% / {x0.mean()*100:.1f}% t {R[-1][-1]:.1f}")
d = pd.DataFrame(R, columns=["who", "chg", "k", "era", "n", "hi", "lo", "t"]).pivot(index=["who", "chg", "k"], columns="era", values=["hi", "lo", "t"]); d.columns = [f"{a}_{b}" for a, b in d.columns]; d.to_csv(panel.H / "out/n3.csv")
s = np.sign(d.t_old) == np.sign(d.t_new); print(len(d), "same sign", round(s.mean(), 2)); d["sc"] = np.minimum(d.t_old.abs(), d.t_new.abs()).where(s, 0); print(d.sort_values("sc").tail(16).round(1).to_string()); print(np.corrcoef(d.t_old, d.t_new)[0, 1].round(2))
