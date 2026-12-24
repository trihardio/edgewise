"""Do the quotes of metals, energy and the S&P lean with their own last 15 minutes?"""
from lib import *
M = {"GOLD": "XAU", "SILVER": "XAG", "WTI": "CL", "COPPER": "COPPER", "NATGAS": "NATGAS", "PLATINUM": "XPT", "PALLADIUM": "XPD", "BRENT": "BZ", "INX": "SPY"}; A = []
for s, b in M.items():
    l = lists(f"KX{s}15M"); l = l[(l.c >= "2026-11-04 12:00") & (l.c < "2026-12-24")]; F = feats(grid(pd.read_parquet(D / f"data/perp_{b}USDT.parquet")), l.o, range(3, 12)); A.append(quotes("fx" if s == "INX" else "m", l).merge(F, on=["t", "k"]).join(l[["yes", "c"]], on="t").assign(coin=s))
j = pd.concat(A, ignore_index=True); j = j[(j.ask < 1) & (j.bid > 0)]; j["mid"] = (j.bid + j.ask) / 2; j["day"] = j.c.dt.date; j.to_parquet(D / "data/metals.parquet")
def slope(z, v):
    w = z.mid * (1 - z.mid); g = pd.DataFrame({"n": (z.yes - z.mid) * z[v], "d": w * z[v] ** 2}).groupby(z.day).sum(); b = g.n.sum() / g.d.sum(); e = g.n - b * g.d; return "%+.3f (%+.1f)" % (b, b * g.d.sum() / np.sqrt((e ** 2).sum()))
G = {"all nine": j, **dict(list(j.groupby("coin"))), "Nov": j[j.c < "2026-12-01"], "Dec": j[j.c >= "2026-12-01"]}
print(pd.DataFrame({n: {v: slope(z, v) for v in ("r5", "r15", "r30", "r60", "i5", "i15")} for n, z in G.items()}).T.to_string())
