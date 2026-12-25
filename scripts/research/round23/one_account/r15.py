"""15. Same coin positions with 20% less coin money on the exchanges: the freed money in bills (A) or in the four other books (B), without and with 1.4% interest on the margin. Five fresh seeds (31 to 35), then the real days."""
import numpy as np, pandas as pd
import sim
from sim import *
from r10 import CASE, EARN
import r5, r11
from r5 import M, sched
W28 = np.where(CR, W27 * .8, W27 * (1 - .8 * .35) / .649); o = []; N = 3000
OPT = {"now": (W27, 2., {}), "A bills outside": (W27, 2., dict(stash=.2)), "B other books": (W28, 2.5, {}), "A + interest": (W27, 2., dict(stash=.2) | EARN(.014)), "B + interest": (W28, 2.5, EARN(.014)), "now + interest only": (W27, 2., EARN(.014)), "A + interest 2.8%": (W27, 2., dict(stash=.2) | EARN(.028))}
if __name__ == "__main__":
    R1, R2 = pd.read_parquet(DT / "R1.parquet")[B6], pd.read_parquet(DT / "R2.parquet")[B6]; k = (R1.mean() - R2.mean()).to_numpy() * 365
    for s in range(31, 36):
        for c, a in CASE.items():
            sim.DEEP = DEEP * a.get("deep", 1.); e = a.get("edge"); e = 1. - (np.random.default_rng(100 + s).random((N, 6)) < .25) if isinstance(e, str) else e; X, hit, out, _ = paths(s, N, edge=e, crash=a.get("crash", .1), fail=a.get("fail", .015)); X -= (k / 365 if a.get("drag") else 0 * k).astype(np.float32)
            for n, (w, f, g) in OPT.items(): W, p = run(X, w, L(f), hit, out, fees=2. if a.get("drag") else 1., **g); o.append(dict(seed=s, case=c, rule=n, **score(W)))
    d = pd.DataFrame(o); d.to_csv(H / "data/r15.csv", index=False)
    for m in ("yr", "bad", "half"): print(m); print(d.pivot_table(index="rule", columns="case", values=m, sort=False).round(2).to_string())
    u = d[d.case == "plan"].pivot(index="seed", columns="rule", values="log"); print("growth over now, least and most of five seeds\n", u.sub(u["now"], axis=0).agg(["min", "mean", "max"]).T.round(2).to_string())
    offs = np.linspace(0, 364, 30).astype(int); idx, X = hist(1); _, X2 = hist(2); w = sched(idx); cs = w[:, CR].sum(1, keepdims=True); wb = np.where(CR, w * .8, w * (1 - .8 * cs) / (1 - cs)); q = {}
    for n, ww, f in (("now", w, 2.), ("B other books", wb, 2.5)):
        for z, x, c in (("", X, 1.), (" 2x costs", X2, 2.)): W, p = run(np.repeat(x[None], 30, 0), ww, L(f), offs=offs, fees=c); q[n + z] = pd.Series(W.mean(0)).pct_change().iloc[1:].set_axis(idx)
    for n, a in q.items(): b = q["now 2x costs" if "2x" in n else "now"]; j = b.std() / a.std(); print(f"{n:24}", M.summ(a), "gain", round(36500 * (a - b).mean(), 2), M.boot(a - b), "equal swings", round(36500 * (a * j - b).mean(), 2), M.boot(a * j - b))
