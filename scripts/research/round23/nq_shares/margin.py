"""Is there room? Share of the US money that the two US books tie up as maintenance margin each day (3x funds 90%, small caps 50%, short 30%: round 22's figures), and what is left for QQQ by day at 25% and at a stricter 30%."""
from port import *
R, R2, T, D = M.data(); v = np.load(M.R22 / "review_us_books_2/data/fd1.npz")["l_vL"]; n = len(pd.read_csv(M.R22 / "review_us_books_2/returns_filing_drift_fresh_hedged_rebuilt.csv")); v = v[-n:]
for a, (cap, fc, fu) in ACC.items():
    w, m = plain_alloc(R, 2027, M.N6, cap, fc, fu); q = w["engineA"] / m["us"] * .9 + w[M.FN] / m["us"] * v * .8
    room = lambda r: (1 - q) / r
    print(a, "US money", round(m["us"], 3), "margin used: middle %.2f, 95%% %.2f, most %.2f" % tuple(np.percentile(q, (50, 95, 100))), "| QQQ by day at 25%%: middle %.1fx, worst 5%% %.1fx, worst %.1fx" % tuple(np.percentile(room(.25), (50, 5, 0))), "| at 30%%: worst 5%% %.1fx" % np.percentile(room(.3), 5), "| days with under 1x (25%%): %.1f%%, under 2x: %.1f%%" % (100 * (room(.25) < 1).mean(), 100 * (room(.25) < 2).mean()))
