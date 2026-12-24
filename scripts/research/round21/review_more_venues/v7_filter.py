"""Is OKX's list a real filter? G on random lists of the same size (each coin in or out for good), and the lab's own order of sets in my engine."""
import sys; sys.path.insert(0, "scripts/research/round21/review_more_venues")
from v1_lean import *
w = np.load(H / "data/w.npz"); q = np.load(H / "data/rf.npz"); r, f, can, L = q["r"], q["f"], q["can"], q["L"]; D1 = days + pd.Timedelta(days=1); W = np.zeros(r.shape)
for a, k in zip(pd.date_range("2025-01-01", periods=4, freq="6MS"), ("GX", "G.okx") * 2): m = (D1 >= a) & (D1 < a + pd.DateOffset(months=6)); W[m] = w[k][m]
print("lab's picks in my engine", stat(pnl(W, r, f)[0]["2025":"2026-12-21"]))
G = {k: Z[f"G_{k}"].astype("float64") for k in ("ttp", "tta", "ls")}; own = pnl(w["G.okx"], r, f)[0]["2024-04":"2026-12-21"]; sh = lambda x: x.mean() / x.std() * 365 ** .5
z = (D1 >= "2024-04-01"); share = (M & L)[z].sum() / M[z].sum(); print("share", round(share, 3), "own", round(sh(own), 2), "since 2025", round(sh(own["2025":]), 2), "no filter", round(sh(pnl(w["G"], r, f)[0]["2024-04":"2026-12-21"]), 2)); rng = np.random.default_rng(3); o = []
for i in range(40):
    k = rng.random(len(C)) < share; x = pnl(weights([G], M & k, can), r, f)[0]["2024-04":"2026-12-21"]; o.append((sh(x), sh(x["2025":])))
o = np.array(o); print("random lists as good, all and since 2025", int((o[:, 0] >= sh(own)).sum()), int((o[:, 1] >= sh(own["2025":])).sum()), "of 40; median", np.median(o, 0).round(2), "best", o.max(0).round(2))
