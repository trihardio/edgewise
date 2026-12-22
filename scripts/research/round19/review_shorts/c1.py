"""Lab's own yearly picks run on this engine (separates engine gaps from pick gaps), and how often random days beat the rule."""
import a3, a6
from a3 import *
L = [(2022, ((3, 45), "weak", 2., "v0c4", 0)), (2023, ((8, 25), "down", "hh5", "t3h60", 1)), (2024, ((8, 25), "down", "hh5", "v0", 0)), (2025, ((3, 45), "weak", 2., "v0c4", 0)), (2026, ((3, 45), "weak", 2., "v0", 0))]
x, T = chain(pk=L); a3.p("lab picks, own engine", x); print("trades", len(T), "R", round(T.R.mean(), 3))
lab = pd.read_csv(H.parent / "shorts/returns_listing_short.csv", index_col=0, parse_dates=True).ret; print("corr with lab", round(x.corr(lab), 3))
print("random runs: sharpe at or above 1.34:", (a6.S[:, 1] >= 1.34).sum(), "cagr at or above 33.1:", (a6.S[:, 0] >= 33.1).sum(), "of", len(a6.S))
import b2
u = b2.ch([(14, .1, 30, "alt"), (14, .1, 30, "alt"), (14, .2, 30, "btc"), (14, .15, 30, "alt"), (30, .2, 30, "alt")]); b2.p("unlock lab picks", u)
l2 = pd.read_csv(H.parent / "shorts/returns_unlock_short.csv", index_col=0, parse_dates=True).ret; print("corr", round(u.corr(l2), 3), "mapped", len(b2.S.columns), "dated", len(b2.pub))
