"""Books that short a drug company's bad-news morning. All versions, 1x and 2x costs and borrow."""
from book import *
d = pd.read_parquet(W / "e_gd.parquet"); d = d[(d.p >= 1) & (d.mc >= 2e7) & (d.mc < 2e9) & (d.gap > -3)].copy(); I = d["items"]; d["news"] = I.str.contains("8.01|7.01") & ~I.str.contains("2.02|3.02|1.01"); d["pa"] = d.p * np.exp(d.gap); d["f2"] = [np.nanmax([a, FEE[min(int(k) + 1, T - 1), int(j)]]) for a, k, j in zip(d.fee, d.k, d.j)]
base = d[d.news & (d.pa >= 1) & (d.dv > 3e5)]; print("events", len(base)); rows = []
for thr in (-.105, -.163, -.223, -.357):
    for H in (3, 5, 10, 21, 42):
        for fc in (.1, .5, 9):
            q = base[(base.gap < thr) & (base.f2 < fc)]; S = sim(q, H, -1, .05); C = sim(q, H, -1, .05, cost=2, borrow=2); nm = f"gap<{100*np.expm1(thr):.0f}% H{H} fee<{fc}"; show(nm, S, C); s = stats(S["ret"]); rows.append(dict(name=nm, **s, c2=stats(C["ret"])["cagr"]))
pd.DataFrame(rows).to_csv(W / "grid_news.csv", index=False)
