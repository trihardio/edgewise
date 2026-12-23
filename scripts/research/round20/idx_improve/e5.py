"""Stage 5: spread the entry days, the rule versions, the sectors; idle rupiah."""
from ex import *; from facts import *; from parkd import parked
np.seterr(all="ignore"); S = "5 spread"; L0, N0 = leaders(), neural(); w = lambda s, x, **k: {**s, "wt": x, **k}; B = [w(L0, .5), w(N0, .5)]
line("base", B, S)
for n in (2, 3, 5): line(f"buy in {n} daily slices", B, S, tranches=n)
W5 = [w(neural(off=o, K=10), .1) for o in range(5)]; line("N split over 5 weekdays", [w(L0, .5)] + W5, S)
line("N: weekdays 0 and 2 only", [w(L0, .5), w(neural(off=0), .25), w(neural(off=2), .25)], S)
line("N: three net sets", [w(L0, .5)] + [w(neural(s), .5 / 3) for s in ("netsm", "neta", "nets2")], S)
line("N: 3 sets x different days", [w(L0, .5)] + [w(neural(s, off=o), .5 / 3) for s, o in (("netsm", 0), ("neta", 2), ("nets2", 4))], S)
Lv = [leaders(q=.85), leaders(q=.9), leaders(q=.95)]; line("L: top 15, 10, 5%", [w(x, .5 / 3) for x in Lv] + [w(N0, .5)], S)
Lt = [leaders(tm=2.5), leaders(tm=3.), leaders(tm=4.)]; line("L: trails 2.5, 3, 4", [w(x, .5 / 3) for x in Lt] + [w(N0, .5)], S)
Lm = [leaders(q=.85, tm=3.), leaders(q=.9, tm=2.5), leaders(q=.95, tm=4.)]; line("L: 3 mixed", [w(x, .5 / 3) for x in Lm] + [w(N0, .5)], S)
line("L 3 mixed, N 3 sets on days", [w(x, .5 / 3) for x in Lm] + [w(neural(s, off=o), .5 / 3) for s, o in (("netsm", 0), ("neta", 2), ("nets2", 4))], S)
for g in (.2, .3, .4, .5): line(f"sector at most {g:.0%}", B, S, gmax=g, grp=SECG)
for c in (.3, .4, .5, .6): line(f"skip if 60d corr over {c} with a holding", B, S, cmax=c)
q = parked(); rp = q["rp"]; S = "6 idle"
line("idle in bills", B, S, rate=rp)
no = np.zeros(T)
def pk(sh, r): return dict(rate=rp * (1 - 0), pshare=sh, pret=r)
line("idle in dollars", B, S, rate=rp, pshare=1., pret=q["usd"], pc=.005, pband=.05); line("idle half dollars", B, S, rate=rp, pshare=.5, pret=q["usd"], pc=.005, pband=.05)
line("idle in gold", B, S, rate=rp, pshare=1., pret=q["gold"], pc=.0125, pband=.05); line("idle half gold", B, S, rate=rp, pshare=.5, pret=q["gold"], pc=.0125, pband=.05)
g = pd.Series(q["goldl"]); u = pd.Series(q["usdl"]); tg = (g > g.rolling(200).mean()).to_numpy(float); tu = (u > u.rolling(100).mean()).to_numpy(float)
line("idle gold while over 200d", B, S, rate=rp, pshare=tg, pret=q["gold"], pc=.0125, pband=.05); line("idle dollars while over 100d", B, S, rate=rp, pshare=tu, pret=q["usd"], pc=.005, pband=.05)
