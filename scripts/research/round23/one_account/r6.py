"""6. What if books are dead, and does a drop rule help? Every book is dead (earns cash, coins 0) with chance p, on its own; the others as planned. Looked at every 91 days after the first `wait` days. Dropped money goes to bills, or to the other books."""
import sys, numpy as np, pandas as pd
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1, 2]; T = pd.read_parquet(DT / "plan.parquet").loc[B6]; vol = T.vol.to_numpy(); pl = T["plan"].to_numpy(); c0 = np.where(CR, 0, CASH)
def mk(kind, z=0., wait=364):
    st = {}
    def f(t, roll, alive):
        if t % 91 == 0: st[t] = np.log(np.maximum(roll, 1e-9)); st["pk"] = np.maximum(st.get("pk", st[t]), st[t])
        if t < wait or t % 91: return alive
        now, y = st[t], (t + 1) / 365
        if kind == "loss": bad = now < z                                                                 # since the start below z (log)
        if kind == "year": bad = now - st[t - 364] < z                                                   # last 12 months
        if kind == "plan": bad = (now / y - (pl - vol ** 2 / 2)) / (vol / np.sqrt(y)) < z                # so many standard errors under its plan
        if kind == "fall": bad = st["pk"] - now > z * vol                                                # fall of more than z yearly swings
        return alive * ~bad
    return f
RU = {"never drop": None, "12 months under zero": ("year", 0.), "12 months under -1 swing": None, "since start under zero": ("loss", 0.), "1 error under plan": ("plan", -1.), "1.65 errors under plan": ("plan", -1.65), "2.3 errors under plan": ("plan", -2.3), "fall over 1 yearly swing": ("fall", 1.), "fall over 1.5 yearly swings": ("fall", 1.5)}; RU.pop("12 months under -1 swing")
if __name__ == "__main__":
    o = []
    for s in S:
        for p in (0., .25, .5):
            dead = np.random.default_rng(100 + s).random((3000, 6)) < p; X, hit, out, _ = paths(s, 3000, edge=1. - dead)
            for n, k in RU.items():
                for red in ((False,) if k is None else (False, True)):
                    seen = {}
                    def d(t, roll, alive, f=mk(*k) if k else None): a = f(t, roll, alive); seen["a"] = a; return a
                    W, c = run(X, W27, L(2.), hit, out, drop=d if k else None, redis=red); a = seen.get("a", np.ones((3000, 6))); o.append(dict(seed=s, p=p, rule=n + (" > others" if red else ""), **score(W), good_dropped=100 * (1 - a)[~dead].mean(), dead_dropped=100 * (1 - a)[dead].mean() if p else np.nan))
    d = pd.DataFrame(o); d.to_csv(H / "data/r6.csv", index=False); print(d.groupby(["p", "rule"], sort=False)[["yr", "log", "dd", "bad", "half", "good_dropped", "dead_dropped"]].mean().round(2).to_string())
