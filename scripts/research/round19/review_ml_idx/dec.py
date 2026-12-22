"""December 2026, the only fresh month, across every net set."""
from rolling import *
import sim as Q
f = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).ret
d = lambda r: round(100 * ((1 + r["2026-12"]).prod() - 1), 1)
for l in ("WIN", "MOON"): print(l, "chains", {t: d(f(ME / f"data/plan_{l}_{t}.csv")) for t in ("lab", "fin", "p", "q", "r", "s", "u", "all", "a", "b", "c", "d", "e")})
r = f(ME / "data/plan_WIN_fin.csv")["2026-12"]; print((100 * r).round(1).tolist())
for nm, K in (("ten", dict()), ("three", dict(n=3, keep=12, use_gate=False))):
    print(nm, "fixed shape", {t: d(sim(scores(t)[0]["sm"], load("a")[1], start="2020-01-02", **K)) for t in ("fin", "p", "q", "r", "s", "u")})
S, g = scores("fin"); lg = []; q = sim(S["sm"], g, start="2025-12-30", log=lg, **kw(SH["10|trail|always"])); a = np.searchsorted(days, pd.Timestamp("2026-11-30"))
print("10|trail|always Dec", d(q)); [print("  ", n, b, "Dec move", round(100 * (Cf[-1, list(names).index(n)] / Cf[a, list(names).index(n)] - 1), 1)) for n, b in Q.HELD]
print([(n, str(b.date()), round(100 * x, 1)) for b, s, n, x, w in lg if s >= pd.Timestamp("2026-12-01")])
