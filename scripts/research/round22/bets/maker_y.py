"""Treasury yield markets: a flat yield pays YES (ties), the quote sits at 50c. Bids for YES inside the spread, one minute each, no maker fee. maker_y.py nov|dec"""
from maker import *
Y = ["2YRRATE", "5YRRATE", "10YRRATE", "30YRRATE"]; j = load("y", Y); j = j[(j.bid > 0) & (j.ask < 1)]; print("rows", len(j), j.c.min(), j.c.max(), "traded next minute", round((j.vol1 > 0).mean(), 2), "contracts", j.vol1.median())
for m in (0, .01, .02, .03):
    b = rest(j, "mid", m); u = b[b.side > 0]; line(f"bid YES at middle - {m}", u, "coin"); line("     offer YES (buy NO)", b[b.side < 0], "coin")
    line("     bid YES, middle .3-.7, minutes 1-9", u[u.mid.between(.3, .7) & (u.k <= 9)], "coin")
line("bid YES at middle - .01 filled on touch", rest(j, "mid", .01, True).query("side > 0"), "coin")
