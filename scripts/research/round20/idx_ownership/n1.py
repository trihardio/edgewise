"""Jumps, not ranks: a holder type's share of the company moves by 1, 3 or 10 points in a month (or shares are turned from paper into scripless form). Both eras,
excess over the same-day universe, bought on session 2 of the next month. Months with a split or share issue over 5% are left out."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); num = W["num"]; sp = num / num.shift(1); same = (sp > .95) & (sp < 1.05); rows = []
E = {}
for k in [*ksig.G, "dep"]:
    d = (W[k] - W[k].shift(1)).where(same)
    for q in (.01, .03, .10): E[f"{k} up {q:.0%}"] = d > q; E[f"{k} down {q:.0%}"] = d < -q
i, c, f = (W[k] - W[k].shift(1) for k in ("LID", "CP", "F")); 
E["retail to corporate 3%"] = same & (i < -.03) & (c > .03); E["corporate to retail 3%"] = same & (i > .03) & (c < -.03); E["retail to foreign 1%"] = same & (i < -.01) & (f > .01); E["foreign to retail 1%"] = same & (i > .01) & (f < -.01)
for nm, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010", "2020-01-03"), ("new", panel.load(["O", "C", "close", "traded", "lock_up", "val20"]), 5e9, "2020-02", "2027")):
    days = m["C"].index; u = (m["val20"] >= mv) & m["traded"]
    for k in (20, 60):
        f = lib.fwd(m, k).clip(-.9, 3).where(u); f = f.sub(f.mean(axis=1), axis=0)
        for e, w in E.items():
            z = ksig.at(w.astype(float), days); z = z[(z.index >= a) & (z.index < b)].reindex(columns=f.columns); x = f.reindex(z.index).where(z == 1); g = x.mean(axis=1).dropna()
            if len(g) < 12: continue
            h = g.groupby(np.arange(len(g)) // (k // 20)).mean(); n = int(x.notna().sum().sum())
            rows.append((e, k, nm, n, len(g), g.mean() * 100, np.nanmedian(x.values) * 100, h.mean() / h.std() * len(h) ** .5))
            lib.log("event", f"n1 {nm} {e} k{k}", "KSEI month jump", f"excess {g.mean()*100:.1f}% t {rows[-1][-1]:.1f} n {n}")
d = pd.DataFrame(rows, columns=["event", "k", "era", "n", "mths", "exc", "med", "t"]).pivot(index=["event", "k"], columns="era", values=["n", "mths", "exc", "med", "t"]); d.columns = [f"{a}_{b}" for a, b in d.columns]
d.round(2).to_csv(panel.H / "out/n1.csv"); s = np.sign(d.exc_old) == np.sign(d.exc_new); print(len(d), "events with both eras; same sign", round(s.mean(), 2)); d["score"] = np.minimum(d.t_old.abs(), d.t_new.abs()).where(s, 0)
print(d.sort_values("score").tail(18).round(1).to_string()); print(d.sort_values("t_new").dropna()[["n_new", "exc_new", "med_new", "t_new", "exc_old", "t_old"]].round(1).iloc[[0, 1, 2, 3, 4, 5, -6, -5, -4, -3, -2, -1]].to_string())
