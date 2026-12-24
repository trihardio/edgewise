"""Filing Drift keeps its own size; Overlooked Results (next close) gets only the money it leaves idle. Judged by the difference at equal swings, against 40 random stand-ins (its returns shifted by whole years' worth of sessions keep their swings and lose their timing)"""
from checks import fdc
from fills import *
z = np.load(W / "fill_next_jr1.0.npz"); x, i = z["x"], z["i"]; g = np.load(RS / "round21/filing_drift_2/data/grid_qo_print.npz"); F, fi = fdc["fast"], np.nan_to_num(g["inv"].astype("f8")); a0 = lambda v: np.r_[0, v[:-1]]; print("======"); hd = lambda r, t: r - t * IWM - .00005 * np.abs(np.diff(t, prepend=0)) - t * .005 / 252
base = hd(F, a0(fi)); base[:a6] = 0
def pot(x, i, w=1.):
    s = w * np.minimum(1, np.maximum(1 - fi, 0) / np.maximum(w * i, 1e-9)); s0, i0 = a0(s), a0(i); tot = a0(fi) + s0 * i0; r = F + s0 * (x - (1 - i0) * TB) - s0 * i0 * TB - .008 * np.abs(np.diff(s, prepend=1)) * i0; r[:a6] = 0; return r, tot
def judge(nm, x, i, w=1., show=True):
    r, t = pot(x, i, w); h = hd(r, t); k = base[a6:].std() / h[a6:].std(); q = TB + (h - TB) * k; d = (q - base)[a6:]
    if show: line(nm, r, t); line("  hedged", h); line("  at Filing Drift's swings", q); print("     adds %.1f points a year (t %.1f), better in %d of 11 years, scale %.2f" % (25200 * d.mean(), d.mean() / d.std() * len(d) ** .5, sum(np.prod(1 + q[yr == y]) > np.prod(1 + base[yr == y]) for y in range(2016, 2027)), k))
    return 25200 * d.mean(), h
line("Filing Drift, hedged", base); _, h = judge("Filing Drift first, ours with the idle money", x, i); judge("ours at half size", x, i, .5)
n = T - a6; o = []
for s in range(40): m = (s + 1) * n // 41; xs, is_ = x.copy(), i.copy(); xs[a6:], is_[a6:] = np.roll(x[a6:], m), np.roll(i[a6:], m); o.append(judge("", xs, is_, show=False)[0])
print("random stand-ins: mean %.1f best %.1f points" % (np.mean(o), max(o)))
