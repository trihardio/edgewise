"""Short side of the same rankings with the fee calibrated by the us_text lab (fee3.npy), and long minus short."""
from lab import *
FEE = np.load(ME.parent / "us_text/data/fee3.npy", mmap_mode="r"); FEE = np.array(FEE[tt][:, J]); p = np.load(D / "b1_pred.npz"); m0 = int(np.flatnonzero(yr[tt] >= 2014)[0]) - 1
print("fee quantiles 300m+", np.nanquantile(FEE[-2][band(3e8)[-2]], [.1, .5, .8, .95]).round(4))
for k, lo, hi in (("all_all_3", 3e8, 1e15), ("all_acct_3", 3e8, 1e15), ("b2_all_3", 2e9, 1e15), ("b2_acct_3", 2e9, 1e15), ("mid_all_3", 2e9, 1e10)):
    P = dense(p[k]); U = band(lo, hi)
    for cap in (9, .03, .01):
        V = U & (FEE < cap)
        for n in (30, 100):
            S, ts, _ = msim(P, V, n, 1, 2., sign=-1, fee=FEE); Lg, tl, _ = msim(P, U, n, 3, 2.); pr(f"{k} short{n} fee<{cap}", S, m0, ts)
            if cap < 1: pr(f"   long+short", Lg + S, m0, ts + tl); pr(f"   short+IWM", IWM + S, m0)
