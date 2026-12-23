"""Window dressing with holdings known: stocks that local funds (mutual funds, insurers, pension funds) hold most, around quarter and year ends. Last known KSEI file, both eras.
Excess over the same-day liquid universe, open to open. offset = sessions from the last session of the quarter (0 = last session)."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); R = []
for era, m, mv, a, b in (("old", panel_long.load(), 2e9, "2010-12", "2020-01"), ("new", panel.load(["O", "C", "close", "traded", "lock_up", "val20"]), 5e9, "2020-03", "2027")):
    days = m["C"].index; O = m["O"].where(m["O"].notna(), m["C"]); u = (m["val20"] >= mv) & m["traded"]
    last = [days[days <= q][-1] for q in pd.date_range(a, b, freq="BQE") if q < days[-1]]
    for k in ("LMF", "LPF", "LIS", "LINST", "FMF", "F", "LID", "LCP"):
        w = ksig.at(W[k], days).reindex(columns=O.columns)
        for lo, hi in ((-10, 0), (-5, 0), (-3, 0), (-1, 0), (0, 5), (0, 10), (0, 20)):
            v = {}
            for d in last:
                i = days.get_loc(d); s, e = i + lo + 1, i + hi + 1          # buy at open of s, sell at open of e
                if e >= len(days) or s < 2: continue
                g = w[w.index < days[s]]; 
                if not len(g) or (days[s] - g.index[-1]).days > 70: continue
                q = g.iloc[-1].where(u.iloc[s - 1]); 
                if q.notna().sum() < 25: continue
                r = O.iloc[e] / O.iloc[s] - 1; r = r.clip(-.6, 1.5).where(q.notna()); rk = q.rank(pct=True); v[d] = (r[rk > .8].mean() - r.mean(), r[rk <= .2].mean() - r.mean(), r.mean())
            x = pd.DataFrame(v, index=["top", "bot", "mkt"]).T * 100; t = lambda s: s.mean() / s.std() * len(s) ** .5; y = x[x.index.month == 12]
            R.append((k, f"{lo}..{hi}", era, len(x), x.top.mean(), t(x.top), x.bot.mean(), t(x.bot), y.top.mean(), (y.top > 0).mean(), x.mkt.mean())); lib.log("event", f"n2 {era} {k} {lo}..{hi}", "quarter-end top fifth by holding", f"{x.top.mean():.2f}% t {t(x.top):.1f}")
d = pd.DataFrame(R, columns=["who", "win", "era", "n", "top", "t_top", "bot", "t_bot", "dec_top", "dec_pos", "mkt"]).pivot(index=["who", "win"], columns="era"); d.columns = [f"{a}_{b}" for a, b in d.columns]; d.to_csv(panel.H / "out/n2.csv")
c = ["top_old", "t_top_old", "top_new", "t_top_new", "bot_old", "t_bot_old", "bot_new", "t_bot_new", "dec_top_old", "dec_top_new", "mkt_old", "mkt_new"]; print(d[c].round(1).to_string())
