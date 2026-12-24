"""Does the guidance book add to Filing Drift (first auction, reviewer's repaired returns)?"""
from raise_book import *
fd = {n: pd.read_csv(RS / f"round21/review_filing_drift_2/returns_{n}_corrected.csv") for n in ("fast", "fast_hedged")}; a = int(np.searchsorted(yr, 2016))
def al(f): s = pd.Series(f.ret.values, pd.to_datetime(f.iloc[:, 0]).values.astype("datetime64[D]")); return np.nan_to_num(s.reindex(days).values)
F, FH = al(fd["fast"]), al(fd["fast_hedged"]); z = np.load(W / "raise_grid.npz"); G, I_ = z["G"].astype("f8"), z["I"].astype("f8"); q = GRID.index((1e9, 63, 20, -9)); r, i, _ = roll(G, I_); m = lambda x, y: np.corrcoef(x[a:], y[a:])[0, 1].round(2)
allv = G.mean(0); iv = I_.mean(0)
for n, x, w in (("fixed 63/20", G[q], I_[q]), ("rolling", r, i), ("mean of 72", allv, iv)):
    h = hedged(x, w); print(n, "corr with FD", m(x, F), "hedged v hedged", m(h, FH), "alpha to FD+IWM"); A = np.c_[np.ones(T - a), F[a:], IWM[a:]]; b, *_ = np.linalg.lstsq(A, x[a:], rcond=None); res = x[a:] - A @ b; se = np.sqrt(np.linalg.inv(A.T @ A)[0, 0] * res.var()); print("   alpha a year %.1f t %.1f, beta FD %.2f IWM %.2f" % (100 * 252 * b[0], b[0] / se, b[1], b[2])); line(n, x, w); line("  hedged", h); line("  half FD, half this (hedged both)", .5 * FH + .5 * h)
line("FD fast", F); line("FD fast hedged", FH)
