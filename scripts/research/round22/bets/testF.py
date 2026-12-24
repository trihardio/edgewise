"""Idea F: Bitcoin's frozen weights on metals, energy and the S&P. testF.py -> data/testF.parquet"""
import json
from lib import *
W = json.load(open(D / "weights_A.json")); KS = (5, 6, 7); A = []; M = {"GOLD": "XAU", "SILVER": "XAG", "WTI": "CL", "COPPER": "COPPER", "NATGAS": "NATGAS", "PLATINUM": "XPT", "PALLADIUM": "XPD", "BRENT": "BZ", "INX": "SPY"}
for s, b in M.items():
    f = D / f"data/perp_{b}USDT.parquet"
    if not f.exists(): print("no bars", s); continue
    l = lists(f"KX{s}15M"); l = l[(l.c >= "2026-11-04 12:00") & (l.c < "2026-12-24")]; F = feats(grid(pd.read_parquet(f)), l.o, KS)
    if F.empty: print(s, "no rows"); continue
    for k in KS: i = F.k == k; F.loc[i, "P"] = logit.prob(np.array(W[str(k)]), F.loc[i, FEAT])
    A.append(quotes("fx" if s == "INX" else "m", l).merge(F, on=["t", "k"]).join(l[["yes", "c", "vol"]].rename(columns={"vol": "V"}), on="t").assign(coin=s))
j = pd.concat(A); j = j[(j.ask < 1) & (j.bid > 0)]; j["mid"] = (j.bid + j.ask) / 2; j["lm"], j["lp"] = lg(j.mid), lg(j.P); j["ls"] = j.lm * (j.k - 6); j["X"] = logit.prob(np.array(W["stack"]), j[["lm", "lp", "ls"]]); j["w"] = np.where(j.c < "2026-12-01", "Nov", "Dec")
j.to_parquet(D / "data/testF.parquet"); print("rows", len(j), "markets", j.t.nunique(), j.c.min(), j.c.max())
for s, g in j.groupby("coin"): print(f"{s:9s} markets {g.t.nunique()} volume {g.V.median():.0f} spread {100 * (g.ask - g.bid).mean():.1f}c loss: model {loss(g.X, g.yes).mean():.4f} quote {loss(g.mid, g.yes).mean():.4f} bars {loss(g.P, g.yes).mean():.4f}")
for g, z in (("frozen five", j[j.coin.isin(["GOLD", "SILVER", "WTI", "COPPER", "NATGAS"])]), ("other four", j[~j.coin.isin(["GOLD", "SILVER", "WTI", "COPPER", "NATGAS"])])):
    for late in (False, True): b = bets(z, .02, late=late); line(f"F {g}, late={late}", b, "coin"); line("   by month", b, "w")
