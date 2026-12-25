"""Claim 1 on Big Money Lean (all 243 averaged), Flow v2, both leans: old form against the gap at every size."""
from lib23 import *
B = {"BML243": (W0["BG"], None), "Leans+list": (ban((W0["BG"] + W0["Gx"]) / 2, bad), None), "Flow+list": (ban(flow(), bad), None)}
print("coins", k, "memecoins", int(MEME.sum()), "days", days[0].date(), days[-1].date())
for nm, (W, _) in B.items():
    end = "2026-12-22"
    s = days[np.flatnonzero(np.abs(W).sum(1))[0]]; print("\n==", nm, "from", s.date(), "gross", round(float(np.abs(W).sum(1)[-900:].mean()), 2), "share of gross in memecoins", round(float(np.abs(W[-900:, MEME]).sum() / np.abs(W[-900:]).sum()), 3))
    for tag, c in (("1x", COST), ("2x", 2 * COST), ("memes .15%", CLOW), ("memes .15% 2x", 2 * CLOW)):
        o = acct(W, cost=c, end=end); print(f" {tag:14} exact {S(o.ret)} cost/yr {36500 * o.cost.mean():.1f} turn/day {o.turn.mean():.3f}", Y(o.ret))
        for x in (.02, .05, .10, .13, .17) if tag != "memes .15% 2x" else (.05,):
            g = acct(W, "gap", x, c, end=end); print(f"    gap {x:.2f} {S(g.ret)} cost/yr {36500 * g.cost.mean():.1f} gain {gain(g.ret, o.ret)}", Y(g.ret) if x in (.05, .13) else "")
