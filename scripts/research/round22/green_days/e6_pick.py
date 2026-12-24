"""The recipe itself chosen each January from earlier years only: 96 recipes run from 2019, then three ways of choosing (greenest, balanced, richest). 2x costs. Saves every recipe's daily returns."""
import itertools, json
from lib import *
P = {"all": REAL, "hedged": [n for n in REAL if n in HEDGED], "no IDX": [n for n in REAL if PL[n] != "id"]}
CF = {f"{p}|{h}|{t}|{g}": (P[p], h, t, GG) for p, h, t, (g, GG) in itertools.product(P, ("erc", "minvar", "half", "money"), (12, 24, 45), (("2", 2.), ("3", 3.), ("3+", (3., 1.5))))}
X, WW = {}, {}
for k, (p, h, t, g) in CF.items():
    try: x, W = go(p, h, g, top=t, years=range(2019, 2027)); X[k] = x; WW[k] = {y: w.to_dict() for y, w in W.items()}
    except ValueError: x, W = go(p, h, g, top=t, years=range(2022, 2027)); X[k] = x; WW[k] = {y: w.to_dict() for y, w in W.items()}    # too few hedged books before 2022
X = pd.DataFrame(X); X.to_parquet(H / "data/recipes.parquet"); json.dump(WW, open(H / "data/recipes_w.json", "w"))
print(X.shape, "recipes with days from 2019:", int(X.loc["2019-06-01"].notna().sum()))
def score(h, goal):
    g = h.apply(lambda s: pd.Series(green(s.dropna())) if s.notna().sum() > 300 else pd.Series(dtype=float)).T
    if goal == "greenest": return g.day + g.week + g.month
    if goal == "sharpe": return g.sr
    if goal == "calm rich": return g.yr.where(g.dd < 15)                          # the most return with a past fall under 15%
    if goal == "richest": return g.yr.where(g.dd < 30)
out = {}; ch = []
for goal in ("greenest", "sharpe", "calm rich", "richest"):
    for n0 in (2019, 0):                                                          # all past years, or the last three
        parts = []
        for y in range(2023, 2027):
            h = X.loc[f"{n0 or y-3}-01-01":f"{y-1}-12-31"]; s = score(h, goal).dropna(); k = s.idxmax(); top = s.nlargest(max(1, len(s) // 5)).index; parts.append((X.loc[str(y), k], X.loc[str(y), top].mean(axis=1))); ch.append((goal, n0, y, k))
        for i, nm in enumerate(("best", "best fifth averaged")): out[f"{goal} {'all past' if n0 else '3 years'} {nm}"] = green(pd.concat([p[i] for p in parts]), True)
for nm, k in (("fixed: all erc 24 g2", "all|erc|24|2"), ("fixed: hedged erc 45 g2", "hedged|erc|45|2"), ("fixed: all money 45 g3+", "all|money|45|3+")): out[nm] = green(X.loc["2023":, k], True)
out["average of all recipes"] = green(X.loc["2023":].mean(axis=1), True)
t = pd.DataFrame(out).T; t.to_csv(H / "data/e6.csv"); print("2023 to November 2026"); print(t[["yr", "sr", "dd", "day", "week", "month", "wd", "wm", "rm", "years"]].map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string()); print("\n".join(f"{a} {b} {y} {k}" for a, b, y, k in ch if b))
