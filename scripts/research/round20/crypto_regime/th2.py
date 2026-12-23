"""Up spikes by year and by state."""
from hr import *
E = pd.read_parquet(D / "th1.parquet"); e = E[(E.sg == 1)]
for w, k in ((1, 3), (1, 4), (2, 3), (4, 3)):
    x = e[(e.w == w) & (e.k == k)]; g = x.groupby("y"); a = (g[["a8", "a24", "a48", "a72", "b24"]].mean() * 100).round(2); a["n"] = g.size(); a["win24"] = g.a24.apply(lambda s: (s > .003).mean()).round(2)
    print(w, k); print(a.to_string())
    print("state thirds a24:", {n: (round(100 * x[m].a24.mean(), 2), int(m.sum())) for n, m in dict(low=x.st < 1 / 3, mid=x.st.between(1 / 3, 2 / 3), high=x.st > 2 / 3).items()})
