"""10. The rule set, one rule on top of the other, against the account of round 22, on the same paths. Five seeds that chose nothing (11 to 15; the rules were picked on 1 to 3). Edges as planned, halved, a quarter of the books dead, double costs, deeper crashes, more failures."""
import sys, numpy as np, pandas as pd
import sim
from sim import *
from r4 import once, hyst
from r6 import mk
S = [int(a) for a in sys.argv[1:]] or [11, 12, 13, 14, 15]; N = 3000; F = (1.5, 2., 2.5)
NOW = {}; BAND = dict(inside=0, across=0, band=.3, check=30); K = {}; EARN = lambda p: dict(idle=[p, p, 0, 0, 0, 0]); CUT = lambda: dict(scale=once(hyst(.15, .08, .5))); DROP = lambda: dict(drop=mk("plan", -2.3), redis=True)
STEP = {"now": lambda: NOW, "band 30%, seen once a month": lambda: BAND, "20% of coin money in bills outside": lambda: dict(stash=.2), "+ interest on margin (1.4%)": lambda: dict(stash=.2) | EARN(.014), "+ half size at -15%, back at -8%": lambda: dict(stash=.2) | EARN(.014) | CUT(), "+ drop a book 2.3 errors under plan": lambda: dict(stash=.2) | EARN(.014) | CUT() | DROP(),
        "only the cut": CUT, "only the drop rule": DROP}
D2 = np.array([.05, .10, .06, .06, .08, .055])                                                    # double costs: what each book loses a year (reviewer's 2x figures, on the plan)
CASE = {"plan": {}, "half the edge": dict(edge=[.5] * 6), "a quarter of the books dead": dict(edge="dead"), "double costs": dict(drag=1), "coin crash 1.5x as deep": dict(deep=1.5), "crash every 5 years": dict(crash=.2), "exchange fails 4% a year": dict(fail=.04)}
if __name__ == "__main__":
    R1, R2 = pd.read_parquet(DT / "R1.parquet")[B6], pd.read_parquet(DT / "R2.parquet")[B6]; k = (R1.mean() - R2.mean()).to_numpy() * 365; T = pd.read_parquet(DT / "plan.parquet").loc[B6]; print("drag of double costs a year", (100 * k).round(1), "plan", (100 * T["plan"]).round(1).to_numpy()); o = []
    for s in S:
        for c, a in CASE.items():
            sim.DEEP = DEEP * a.get("deep", 1.); e = a.get("edge"); e = 1. - (np.random.default_rng(100 + s).random((N, 6)) < .25) if isinstance(e, str) else e; X, hit, out, _ = paths(s, N, edge=e, crash=a.get("crash", .1), fail=a.get("fail", .015)); X -= (k / 365 if a.get("drag") else 0 * k).astype(np.float32)
            for n, fn in STEP.items():
                for f in (F if c in ("plan", "half the edge") else (2.,)): W, p = run(X, W27, L(f), hit, out, fees=2. if a.get("drag") else 1., **fn()); o.append(dict(seed=s, case=c, rule=n, f=f, **score(W), cost=100 * p.mean()))
        pd.DataFrame(o).to_csv(H / "data/r10.csv", index=False); print("seed", s, flush=True)
    d = pd.DataFrame(o)
    for c in CASE: print(c); print(d[(d.case == c) & (d.f == 2)].groupby("rule", sort=False)[["yr", "lo", "hi", "log", "dd", "bad", "half", "down", "cost"]].mean().round(2).to_string())
    for c in ("plan", "half the edge"):
        g = d[d.case == c].groupby(["seed", "rule"], sort=False).apply(lambda z: pd.Series(dict(log=np.interp(T0[z.name[0]], z.bad, z.log), yr=np.interp(T0[z.name[0]], z.bad, z.yr)))) if (T0 := d[(d.case == c) & (d.rule == "now") & (d.f == 2)].set_index("seed").bad) is not None else 0
        for m in ("log", "yr"): u = g[m].unstack("rule")[list(STEP)]; v = u.sub(u["now"], axis=0); print(c, "| gain at the bad case of today's account,", m, "\n", pd.DataFrame(dict(mean=v.mean(), least=v.min(), most=v.max())).round(2).to_string())
