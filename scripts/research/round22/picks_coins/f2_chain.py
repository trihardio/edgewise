"""Yearly choice among the 432 pick books, and what each knob does on average over all the others."""
from lib import *

R = pd.read_parquet(H / "data/f1.parquet")
R.columns = pd.MultiIndex.from_tuples([tuple(c.split("|")) for c in R.columns], names=["score", "stop", "target", "days", "n", "size"])
print(R.shape, "worst day of any version", round(100 * float(R.min().min()), 1))


def chain(R, best, first=2022):
    o, pk = [], {}
    for y in range(first, 2027):
        p = R[:f"{y - 1}-12-30"]
        t = (p.mean() / p.std()).nlargest(best).index
        pk[y] = "|".join(t[0])
        o.append(R.loc[str(y), t].mean(axis=1))
    return pd.concat(o), pk


C = {}
for b in (1, 10, 40):
    C[b], pk = chain(R, b)
    print("best", b, st(C[b]), pk if b < 11 else "")
C["all"] = R["2022":].mean(axis=1)
print("all 432 averaged", st(C["all"]))
q = R["2022":]
sh = lambda x: x.mean() / x.std() * 365 ** .5
eq = lambda x: 100 * ((1 + x).prod() ** (365 / len(x)) - 1)
dd = lambda x: 100 * (1 - (1 + x).cumprod() / (1 + x).cumprod().cummax()).max()
for lv in R.columns.names:
    print(lv, {k: (round(float(sh(q.xs(k, axis=1, level=lv)).mean()), 2), f"{eq(q.xs(k, axis=1, level=lv)).mean():.0f}% a year", f"fall {dd(q.xs(k, axis=1, level=lv)).mean():.0f}%", f"worst day {100 * q.xs(k, axis=1, level=lv).min().mean():.0f}%") for k in R.columns.unique(lv)})
f = q.xs("flow+floww", axis=1, level="score")
print("within flow+floww, 7 days, 10 a side:")
for (s, t, d, n, z), v in f.items():
    if d == "7" and n == "10":
        print(f"  stop {s:5s} target {t:5s} {z:6s}", {k: v_ for k, v_ in st(v).items() if k in ("cagr", "sharpe", "dd", "worst")})
C[10].rename("ret").rename_axis("date").to_csv(H / "data/chain10.csv")
C[1].rename("ret").rename_axis("date").to_csv(H / "data/chain1.csv")
pd.DataFrame({str(k): v for k, v in C.items()}).to_parquet(H / "data/f2.parquet")
