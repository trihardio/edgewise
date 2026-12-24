"""Is it the entry, the state or the exit? The trail exit on: the file's own signal, random hours in the same state, any liquid stock in the same market
hours, an hour late, double costs. Then all eight hourly files in one account, and years, green days and sameness for the two best."""
import pickle

from hourly import EX, STEMS
from base import *  # noqa: F403

m = panel(); T = Table(m); D = {w: pickle.load(open(DATA / f"hourly_{w}.pkl", "rb")) for w in ("replay", "design")}; W = dict(replay=("2020-05-29", "2023-01-06"), design=("2025-04-24", "2026-12-21")); TR = 3
f = lambda s: {k: round(float(v), 2) for k, v in stats(s).items()}
def day(q): g = q.groupby("tin").ret.mean(); return round(float(g.mean() / g.std() * len(g) ** .5), 1) if len(g) > 5 else None  # noqa: E302, E704
def get(w, i, e, bull=True, cost=1.): d = D[w]; return d[d.si.isin(i if isinstance(i, list) else [i]) & (d.ex == e) & (d.cost == cost) & (d.bull | (not bull))].drop(columns=["ex", "cost"])  # noqa: E302, E704
def acc(q, w, seeds=5, **kw): r = [account(T, q.drop(columns="si"), start=W[w][0], seed=k, **kw)[:W[w][1]] for k in range(seeds)]; return r[int(np.argsort([stats(s)["cagr"] for s in r])[seeds // 2])]  # noqa: E302, E704
print("trail exit, bull market only. R a trade (t by day) in 2020-22 | 2025-26, then the account in each")
for i in [0, 1, 3, 4, 5, 6, 7, 8]:
    o = []
    for nm, e, c in (("signal", TR, 1.), ("random hour", 6, 1.), ("any stock", 7, 1.), ("hour late", 8, 1.), ("2x costs", TR, 2.)):
        a, b = get("replay", i, e, cost=c), get("design", i, e, cost=c); o.append(f"{nm} {a.R.mean():.2f} ({day(a)}) | {b.R.mean():.2f} ({day(b)}) acc {f(acc(a, 'replay', 3))['cagr']:.0f}/{f(acc(b, 'design', 3))['cagr']:.0f}")
    print(STEMS[i][13:].ljust(24), " ;; ".join(o), flush=True)
print("all eight files, one account, trail:")
E8 = [0, 1, 3, 4, 5, 6, 7, 8]; keep = {}
for nm, bull, kw in (("bull, 1% risk, 20% a stock", True, {}), ("any regime, 1% risk", False, {}), ("bull, ten slots of 10%", True, dict(slots=10, wmax=.1, risk=9.)), ("bull, 0.5% risk, 10% a stock", True, dict(risk=.005, wmax=.1))):
    for c in (1., 2.):
        P = []
        for w in W: q = get(w, E8, TR, bull, c).sort_values(["tin", "j"]).drop_duplicates(["j", "tin"]); P.append(acc(q, w, **kw))
        s = pd.concat(P); keep[nm, c] = s; print("  ", nm, f"costs x{c:g}", "2020-22", f(P[0]), "| 2025-26", f(P[1]), {y: round(float(v), 1) for y, v in years(s).items()}, flush=True)
for i, e in ((8, TR), (3, TR)):
    P = [acc(get(w, i, e), w, 7) for w in W]; s = pd.concat(P); g = lambda q: round(100 * float((s.groupby(s.index.to_period(q)).apply(lambda x: (1 + x).prod() - 1) > 0).mean())); a = pd.concat([get(w, i, e) for w in W])
    print(STEMS[i], "bull, trail:", f(P[0]), f(P[1]), "| green days", round(100 * float((s > 0).mean())), "invested", round(100 * float((s[s != 0] > 0).mean())), "weeks", g("W"), "months", g("M"), "worst", round(100 * float(s.min()), 1), s.idxmin().date(), "| days", a.tin.nunique(), "win", round(100 * float((a.ret > 0).mean())), "avg", round(100 * float(a.ret.mean()), 2), "loss", round(100 * float(a.ret[a.ret < 0].mean()), 2), "R", round(float(a.R.mean()), 2)); s.rename("ret").rename_axis("date").to_csv(HERE / f"returns_{STEMS[i][4:]}_trail.csv")
s = keep["bull, 1% risk, 20% a stock", 1.]; s.rename("ret").rename_axis("date").to_csv(HERE / "returns_hourly_eight_trail.csv")
