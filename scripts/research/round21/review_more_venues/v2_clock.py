"""OKX clock, my own test: the all-accounts ratio falls on the day the price rises. Correlation (Spearman, per month) of its log change at stamp s with the return of calendar day s and of day s-1. Same for Gate."""
import sys; sys.path.insert(0, "scripts/research/round21/review_more_venues")
from v1_lean import *
P = pd.DataFrame(O, grid, C).ffill(); P0 = P[P.index.hour == 0]; ret = np.log(P0.shift(-1) / P0).reindex(days)      # return of calendar day D
X0 = raw_okx(); G = pd.DataFrame(np.where(Z["G_ls"] > 0, Z["G_ls"], np.nan), days, C)
keep = [c for c in C if c in X0["ls"]]
for n, x in (("okx", np.log(X0["ls"].reindex(days)).diff()), ("gate", np.log(G).diff())):
    rows = {}
    for lag in (1, 0, -1):
        a, b = x.reindex(columns=keep), ret.shift(lag)[keep]; m = pd.DataFrame(M, days, C)[keep]
        rows[f"ret of s{-lag:+d}"] = pd.Series({k: a[m].loc[k].stack().corr(b[m].loc[k].stack(), method="spearman") for k in ("2024", "2025", "2026-05", "2026-06", "2026-07")} | {k: a[m].loc[u:v].stack().corr(b[m].loc[u:v].stack(), method="spearman") for k, u, v in (("Aug1-7", "2026-08-01", "2026-08-07"), ("Aug8-12", "2026-08-08", "2026-08-12"), ("Aug13-20", "2026-08-13", "2026-08-20"), ("Aug21-31", "2026-08-21", "2026-08-31"), ("Sep-Dec", "2026-09-01", "2026-12-22"))})
    print(n); print(pd.DataFrame(rows).round(2).to_string())
