"""Raised guidance in the press release: by year, size, first-day reaction, and against other earnings 8-Ks."""
from ev2 import *
e = pd.read_parquet(W / "e_guideup.parquet"); e = e[(e.p >= 3) & (e.mc >= 3e8) & ~(e.dv20 < 2e6)]; e["er"] = e["items"].str.contains("2.02"); e["dg"] = e.day0
print("n", len(e), "with earnings item", int(e.er.sum())); show = lambda lab, q: print(f"{lab:18s}", line(q, "x", (1, 5, 21, 42, 63, 126)))
show("earnings item", e[e.er]); show("no earnings item", e[~e.er])
q = e[e.er]
for lab, m in (("gap<-3%", q.gap < -.03), ("-3..0", q.gap.between(-.03, 0)), ("0..3", q.gap.between(0, .03)), ("3..8", q.gap.between(.03, .08)), (">8%", q.gap > .08)): show("open " + lab, q[m])
for lab, m in (("0.3-1b", q.mc < 1e9), ("1-3b", q.mc.between(1e9, 3e9)), ("3-10b", q.mc.between(3e9, 1e10)), (">10b", q.mc > 1e10), ("m126>0.2", q.m126 > .2), ("m126<0", q.m126 < 0)): show(lab, q[m])
print("63d by year", {int(y): (round(100 * v.x63.mean(), 1), len(v)) for y, v in q.groupby("y")})
