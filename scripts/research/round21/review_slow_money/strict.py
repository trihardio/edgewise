"""Basket 3 points a year lower in every year: names that died have no dividend on file, so the basket never could pick them, after 2020 either."""
from rupiah import *
B = pd.read_parquet(ME / "data/baskets.parquet"); X, V = account(B, 0.001); X0 = X.copy(); X["DIV"] -= .03 / 252
c, w, _ = go(X, V, "basket 3 points off, all years"); print(years(c)); c.rename("ret").rename_axis("date").to_csv(ME / "data/rupiah_basket3off.csv")
X4, V4 = account(B, 0.001, "tax20", .15); X4["DIV"] -= .03 / 252; c, w, _ = go(X4, V4, "the same, with deposit and US dividend tax"); print(years(c), "without 2025", stats(c[c.index.year != 2025], X4.cash)); c.rename("ret").rename_axis("date").to_csv(ME / "data/rupiah_strict.csv")
A = ["DIV", "SPX", "NDX", "GLD"]; Z = X4["2006":]; R = Z[A].to_numpy(); f = lambda W: pd.Series(R @ np.array(W) + Z.cash.to_numpy() * (1 - sum(W)), Z.index)
print("equal four, 3 points off + taxes", stats(f([.25] * 4), Z.cash), "S&P", stats(Z.SPX, Z.cash), "0.7 of equal four", stats(f([.175] * 4), Z.cash))
