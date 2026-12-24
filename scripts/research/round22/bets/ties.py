"""Yields and the peso: how often does the average end exactly where it began (pays YES), and is it in the quote? ties.py nov|dec"""
from maker import *
R = []
for s in ("2YRRATE", "5YRRATE", "10YRRATE", "30YRRATE", "USDMXN"):
    l = lists(f"KX{s}15M"); l["v"] = pd.to_numeric(l.value.str.replace(",", ""), errors="coerce"); l = l[(l.c < "2026-12-01") == nov]; tie = (l.v == l.strike); j = load("y", [s]); j = j[(j.bid > 0) & (j.ask < 1)]; r = {"markets": len(l), "yes": l.yes.mean(), "tie": tie.mean(), "yes without ties": l.yes[~tie].mean(), "spread": 100 * j.sp.mean(), "contracts": l.vol.median()}
    for k in (1, 3, 6, 10, 13): z = j[j.k == k]; r[f"mid k{k}"] = z.mid.mean(); r[f"YES c k{k}"] = 100 * (z.yes - z.ask - fee(z.ask)).mean()
    print(s, {a: round(float(b), 3) for a, b in r.items()}); R.append(j)
j = pd.concat(R)
for a, b in ((1, 4), (5, 9), (10, 13)):
    z = j[j.k.between(a, b)]; f = z[z.mid.between(.35, .65)]
    for n, x in (("YES", f.yes - f.ask - fee(f.ask)), ("NO", f.bid - f.yes - fee(f.bid))): line(f"{n} near the middle, minutes {a}-{b}", f.assign(pl=x, cost=0.), "coin")
