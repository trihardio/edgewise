"""Tilt the Vote Book's own targets by 20-session strength: same names, same money, more in the fast ones."""
from fs import *; import time
t = time.time(); r0 = Q(W0)["2011":]; print("sec", round(time.time() - t, 2)); line("Vote Book, repaired", r0, r0, True)
r, tr, i = Q(W0, full=True); print("invested", i.inv["2011":].mean().round(3), "turn/y", round(i.turn["2011":].mean() * 243, 1))
S = roll_rank(pd.Series(BR).rolling(5).mean()); p = {n: prank(lagk(n), np.isfinite(m("C"))) for n in (10, 20, 40)}; pu = {n: prank(lagk(n)) for n in (20,)}
sm = lambda x, k: pd.DataFrame(x).rolling(k, min_periods=1).mean().to_numpy("float32")
def tilt(z, lo, hi, thr=0., same=True):
    """weights x lo for the slowest, x hi for the fastest (linear in rank), only when the market state is above thr"""
    f = np.where((S >= thr)[:, None], lo + (hi - lo) * np.nan_to_num(z, nan=.5), 1.); W = np.asarray(W0) * f
    if same: a, b = np.asarray(W0).sum(1), W.sum(1); W *= np.where(b > 0, a / np.maximum(b, 1e-9), 1)[:, None]
    return W.astype("float32")
n = 0
for nm, z in (("p10", p[10]), ("p20", p[20]), ("p40", p[40]), ("p20 5d mean", sm(p[20], 5)), ("p20 in the pool", pu[20])):
    for lo, hi in ((.5, 1.5), (0, 2)):
        for thr in (0., .6):
            line(f"{nm} {lo}-{hi} state>{thr}", Q(tilt(z, lo, hi, thr))["2011":], r0); n += 1
for lo, hi in ((.5, 1.5), (0, 2)):
    for c in (.15, .2): line(f"p20 {lo}-{hi} cap {c}", Q(tilt(p[20], lo, hi), smax=c)["2011":], r0); n += 1
line("plain cap 15%", Q(W0, smax=.15)["2011":], r0); line("plain cap 20%", Q(W0, smax=.2)["2011":], r0)
for lo, hi in ((1.5, .5),): line("REVERSED p20 1.5-0.5", Q(tilt(p[20], lo, hi))["2011":], r0); n += 1
log("b1", n + 2, "tilt of the Vote Book targets by 10, 20, 40 session strength")
