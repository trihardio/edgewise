"""Is it the ranking or the averaging? Random fixed sets of five, the single runs' middle, and rank luck year by year."""
from cx_a import *
rng = np.random.default_rng(3); live = account(best(1), "2021-01-01"); five = account(best(5), "2021-01-01"); out = []
for i in range(12):
    s = [SETTINGS[j] for j in rng.choice(72, 5, replace=False)]; r = account({y: s for y in range(2021, 2027)}, "2021-01-01"); a = stats(r); out.append((a["cagr"], a["sharpe"], a["dd"])); print(i, out[-1], flush=True)
print("random five, middle", np.median(out, 0)); X = G["2021":]
c = pd.Series({v: stats(X[v])["cagr"] for v in SETTINGS}); print("the 72 alone", c.describe().round(2).to_dict())
print("where the picks finished in their own year (share of the 72 they beat):")
for y in range(2021, 2027):
    p = ((1 + G[G.index.year == y]).prod() - 1).rank(pct=True); print(y, "single", round(p[RANK[y][0]], 2), "five", [round(p[v], 2) for v in RANK[y][:5]], "middle", round(p[RANK[y][:5]].mean(), 2))
for y in range(2021, 2027): print(y, "rank corr past to this year", round(G[G.index.year < y].mean().corr(G[G.index.year == y].mean(), method="spearman"), 2))
