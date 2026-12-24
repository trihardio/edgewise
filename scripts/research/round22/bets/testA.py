"""The frozen round 21 rule on Bitcoin after 10 December and on eight other coins it never saw."""
import json
from lib import *
W = json.load(open(D / "weights_A.json")); KS = (5, 6, 7); A = []
for s in "BTC ETH SOL XRP DOGE HYPE ZEC BNB NEAR".split():
    l = lists(f"KX{s}15M"); l = l[l.c >= ("2026-12-10 23:31" if s == "BTC" else "2026-11-04 12:00")]; p = grid(pd.read_parquet(D / f"data/perp_{s}USDT.parquet")); F = feats(p, l.o, KS)
    for k in KS: i = F.k == k; F.loc[i, "P"] = logit.prob(np.array(W[str(k)]), F.loc[i, FEAT])
    A.append(quotes("c", l).merge(F, on=["t", "k"]).join(l[["yes", "c", "vol"]].rename(columns={"vol": "V"}), on="t").assign(coin=s))
j = pd.concat(A); n0 = len(j); j = j[(j.ask < 1) & (j.bid > 0)]; print("rows", n0, "with both quotes", len(j), "markets", j.t.nunique(), j.c.min(), j.c.max()); j["mid"] = (j.bid + j.ask) / 2; j["lm"], j["lp"] = lg(j.mid), lg(j.P); j["ls"] = j.lm * (j.k - 6); j["X"] = logit.prob(np.array(W["stack"]), j[["lm", "lp", "ls"]]); j["w"] = np.where(j.c < "2026-12-01", "Nov", "Dec")
j.to_parquet(D / "data/testA.parquet")
for s, g in j.groupby("coin"): print(f"{s:5s} rows {len(g)} spread {100 * (g.ask - g.bid).mean():.1f}c loss: model {loss(g.X, g.yes).mean():.4f} quote {loss(g.mid, g.yes).mean():.4f} bars {loss(g.P, g.yes).mean():.4f}")
for late in (False, True):
    b = bets(j[j.coin == "BTC"], .02, late=late); line(f"A1 Bitcoin since 11 Dec, late={late}", b); b = bets(j[j.coin != "BTC"], .02, late=late); line(f"A2 eight coins, late={late}", b, "coin"); line("   by month", b, "w")
for ed in (0, .01, .03, .05): line(f"A2 edge {ed} (for shape only)", bets(j[j.coin != "BTC"], ed), "w")
