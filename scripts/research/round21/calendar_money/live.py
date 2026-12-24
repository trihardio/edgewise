"""What the clock wants next: the 20 versions picked for 2027 on data up to today, and the next sessions' weight from the Treasury's own schedule."""
import collections, numpy as np, pandas as pd, clock, book
from book import r, bill, net
N = pd.DataFrame({k: net(w, r) - bill for k, w in clock.GRID.items()}); b = (N.mean() / N.std()).nlargest(20).index; b26 = (N[:"2025"].mean() / N[:"2025"].std()).nlargest(20).index
for y, z in (("2026", b26), ("2027", b)): print(y, "picks (sessions before, sessions after, month-end sessions, refunding months only, TIPS too):", *map(tuple, z), sep="\n  ")
print("next long auctions:", clock.A[clock.A.d > "2026-12-22"][["d", "n", "term", "tips"]].head(9).to_string(index=False))
print("neighbours, whole sample 2008-26, average Sharpe over cash by setting"); m = N["2008":].mean() / N["2008":].std() * 252 ** .5
for i, n in enumerate(("before", "after", "month end", "refunding only", "TIPS too")): print(" ", n, m.groupby(level=i).mean().round(2).to_dict())
