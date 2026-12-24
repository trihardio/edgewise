"""The yearly chooser: each January take the version(s) with the best Sharpe on all earlier days (from August 2021), trade the year, chain the years. Also by quarter of the menu and by start day."""
from lib import *

R = pd.read_parquet(H / "data/c3.parquet")
R.columns = pd.MultiIndex.from_tuples([eval(c) if isinstance(c, str) else c for c in R.columns])
R = R.where(R > -.99)
bad = R.columns[(R.min() <= -.5)]
print("versions", R.shape[1], "of them ruined or down 50% in a day:", len(bad), sorted({c[1] for c in bad}))


def chain(R, best, a=2022):
    o, pk = [], {}
    for y in range(a, 2027):
        p = R[:f"{y - 1}-12-30"]
        s = (p.mean() / p.std()).where(p.notna().sum() > 120)
        t = s.nlargest(best).index
        pk[y] = t[0]
        o.append(R.loc[str(y), t].mean(axis=1))
    return pd.concat(o), pk


for b in (1, 10, 30):
    c, pk = chain(R, b)
    print("best", b, st(c), "first choice", {y: "|".join(map(str, k)) for y, k in pk.items()})
al = R["2022":].mean(axis=1)
print("all versions averaged", st(al))
for nm in ("flow", "floww", "flow+floww", "oi+tk", "tk", "flow+lean", "flow+floww+oi+lean+pmean", "lean", "mlb"):
    q = R["2022":].loc[:, [c for c in R.columns if c[1] == nm]]
    print(f"{nm:26s}", st(q.mean(axis=1)))
