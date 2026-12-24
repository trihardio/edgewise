"""Simple jump books: small company, first session after the earnings release closes up by X, buy the next open, hold H"""
from book22 import *
e = pd.read_parquet(W / "ern_tab.parquet"); e = e[(e.p0 >= 2) & (e.mc >= 5e7) & (e.mc < 3e8) & (e.k > 1000)].copy(); e["hs"] = spread(e.j.values, e.ent.values, e.mc.values); e["sc"] = e.day0
print("half-spread charged, median", e.hs.median().round(4), "share under 1.5%", (e.hs < .015).mean().round(2)); line("IWM", IWM); line("SPY", SPY)
for hi in (1.5e8, 3e8):
    for x in (.06, .1):
        for H in (21, 42, 63):
            u = e[(e.mc < hi) & (e.day0 > x) & (e.hs < .015)]; r, i, t = book(u, H, 20); line(f"<{hi/1e6:.0f}m jump>{x} H{H} n20", r, i)
u = e[(e.mc < 1.5e8) & (e.day0 > .06) & (e.hs < .015)]; r, i, t = book(u, 21, 20); line("  hedged", hedged(r, i)); r, i, t = book(u, 21, 20, cost=2); line("  2x cost", r, i); r, i, t = book(u, 21, 20, oc=2); line("  open pays 2 spreads", r, i); print(len(t), "win", (t.ret > 0).mean().round(2), "mean", t.ret.mean().round(4))
