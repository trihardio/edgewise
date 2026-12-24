"""Hourly files: exit and gate chosen on April 2020 to January 2023 only, read once on April 2025 to December 2026. Then sameness and luck."""
import itertools
import pickle

from hourly import EX, STEMS
from base import *  # noqa: F403

m = panel(); T = Table(m); D = {w: pickle.load(open(DATA / f"hourly_{w}.pkl", "rb")) for w in ("replay", "design")}; W = dict(replay=("2020-05-29", "2023-01-06"), design=("2025-04-24", "2026-12-21")); GT = ["all", "bull", "S>1", "bull, S>1", "S>2"]
f = lambda s: {k: round(float(v), 2) for k, v in stats(s).items()}
def acc(i, e, gate, w, seeds=3, cost=1., **kw):  # noqa: E302
    d = D[w]; q = d[(d.si == i) & (d.ex == e) & (d.cost == cost) & (d.bull | ("bull" not in gate)) & (d.S > {"S>1": 1, "bull, S>1": 1, "S>2": 2}.get(gate, -99))].drop(columns=["ex", "cost", "si"])
    r = [account(T, q, start=W[w][0], seed=k, **kw)[:W[w][1]] for k in range(seeds)]; return r[int(np.argsort([stats(s)["cagr"] for s in r])[seeds // 2])], q
use = [k for k in range(len(EX)) if not EX[k].startswith("CONTROL")]; ctl = len(EX) - 1; rows = []; ser = {}
for i, e, gt in itertools.product(range(9), range(len(EX)), GT):
    a, qa = acc(i, e, gt, "replay"); b, qb = acc(i, e, gt, "design"); ser[(i, e, gt)] = (a, b); rows.append((i, e, gt, stats(a)["sh"], float(stats(a)["cagr"]), stats(b)["sh"], float(stats(b)["cagr"]), stats(b)["dd"], len(qb), round(qb.R.mean(), 2) if len(qb) else 0))
R = pd.DataFrame(rows, columns=["i", "e", "gate", "sh1", "c1", "sh2", "c2", "dd2", "n2", "R2"]); V = R[R.e != ctl]
print("versions", len(V), "rank correlation of Sharpe between the two periods", round(V.sh1.corr(V.sh2, method="spearman"), 2)); print("mean Sharpe by exit, period 1 and 2", {EX[k]: (round(g.sh1.mean(), 2), round(g.sh2.mean(), 2)) for k, g in R.groupby("e")}); print("by gate", {k: (round(g.sh1.mean(), 2), round(g.sh2.mean(), 2)) for k, g in V.groupby("gate")})
for i, st in enumerate(STEMS):
    q = V[V.i == i]; b = q.loc[q.sh1.idxmax()]; w = R[(R.i == i) & (R.e == 0) & (R.gate == "all")].iloc[0]; g = R[(R.i == i) & (R.e == 1) & (R.gate == "all")].iloc[0]; c = R[(R.i == i) & (R.e == ctl) & (R.gate == b.gate)].iloc[0]
    print(st[13:].ljust(24), "chosen on 2020-22:", EX[b.e], "|", b.gate, "| 2025-26:", dict(cagr=round(b.c2, 1), sh=b.sh2, dd=b.dd2, n=b.n2, R=b.R2), "| as written", round(w.c2, 1), w.sh2, "| as graded", round(g.c2, 1), g.sh2, "| random hour", round(c.c2, 1), c.sh2, flush=True)
b = V.loc[V.sh1.idxmax()]; print("best of all on 2020-22:", STEMS[b.i], EX[b.e], b.gate, b.to_dict())
top = V.nlargest(10, "sh1"); s2 = sum(ser[(x.i, x.e, x.gate)][1] for x in top.itertuples()) / 10; print("the ten best of 2020-22 together, 2025-26:", f(s2), {y: round(float(v), 1) for y, v in years(s2).items()})
y = pd.read_csv(HERE / "returns_year_high_leaders.csv", index_col=0, parse_dates=True).ret; orb = pd.concat(ser[(3, 3, "bull")]); print("opening range, trail, bull against Year-High Leaders: daily correlation", round(float(orb.corr(y)), 2), "| same days: this", f(orb), "leaders", f(y.reindex(orb.index)), "half each", f((orb + y.reindex(orb.index)) / 2))
pd.concat(ser[(int(b.i), int(b.e), b.gate)]).rename("ret").rename_axis("date").to_csv(HERE / "returns_hourly_chosen.csv"); s2.rename("ret").rename_axis("date").to_csv(DATA / "hourly_top10.csv")
