"""Twins: pairs whose hourly returns agree so closely that they are one asset (merger, rename, wrapped). Found from the last 14 days only, checked weekly."""
from core import *
r = L("r"); U = uni(250, age=14, minqv=5e5); rows = []
for d in range(30, ND, 7):
    m = np.flatnonzero(U[:, d]); a = r[m, (d-14)*24:d*24]; ok = np.isfinite(a).mean(1) > .95; m, a = m[ok], np.nan_to_num(a[ok]); a = np.clip(a, -.3, .3); s = a.std(1); c = np.corrcoef(a); i, j = np.nonzero(np.triu(c, 1) > .93)
    for x, y in zip(i, j): rows.append((d, m[x], m[y], c[x, y], np.std(a[x]-a[y])))
W = pd.DataFrame(rows, columns="d i j c td".split()); W.to_parquet(D/"twins.parquet"); g = W.groupby(["i", "j"]).agg(n=("d", "size"), first=("d", "min"), last=("d", "max"), c=("c", "mean"), td=("td", "mean")).reset_index().sort_values("n", ascending=False)
print(len(g), "pairs"); print("\n".join(f"{SYM[a.i][:-4]}/{SYM[a.j][:-4]} weeks {a.n} {days[a.first].date()}..{days[a.last].date()} corr {a.c:.3f} hourly spread sd {a.td*1e4:.0f}bp" for a in g.head(40).itertuples()))
