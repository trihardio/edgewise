"""The alarm rules. Each takes r (paths x days, daily returns of the book on paper, after costs), m1 (planned mean a day), m0 (mean a day without an edge) and gives on[path, day]: is the book held on that day, decided from days before it."""
import numpy as np
def swing(r, n=60, s0=None):
    """swing of the last n days, known the day before; the first days use s0"""
    c = np.cumsum(np.pad(r.astype(np.float64) ** 2, ((0, 0), (1, 0))), 1); T = r.shape[1]; out = np.empty(r.shape, np.float32); s0 = r.std() if s0 is None else s0
    for t in range(T): a = max(0, t - n); k = t - a; out[:, t] = np.sqrt((c[:, t] - c[:, a] + (n - k) * s0 ** 2) / n)
    return np.maximum(out, .3 * s0)
def latch(bad, good):
    on = np.ones(bad.shape, bool); s = np.ones(len(bad), bool)
    for t in range(bad.shape[1]): s = np.where(s, ~bad[:, t], good[:, t]); on[:, t] = s
    return on
def fall(r, m1, m0, k=1., back=.5):
    """out when the paper account is k yearly swings under its top, back when it is less than back x k under it"""
    e = np.cumsum(r, 1); e = np.pad(e, ((0, 0), (1, 0)))[:, :-1]; d = (np.maximum.accumulate(e, 1) - e) / (r.std() * 365 ** .5); return latch(d > k, d < back * k)
def roll(r, m1, m0, L=365, out=0., back=.5):
    """out when the Sharpe ratio of the last L days is under out, back over back"""
    c = np.pad(np.cumsum(r, 1), ((0, 0), (1, 0)))[:, :-1]; q = np.full(r.shape, np.nan); q[:, L:] = (c[:, L:] - c[:, :-L]) / (r.std() * 365 ** .5 * L / 365); return latch(q < out, ~(q < back))
def ratio(r, m1, m0, L=365, x=1.):
    """out when costs ate more than x of what the book made before costs in L days, back under x/2"""
    c = np.pad(np.cumsum(r - m0, 1), ((0, 0), (1, 0)))[:, :-1]; g = np.full(r.shape, np.inf); g[:, L:] = c[:, L:] - c[:, :-L]; k = -m0 * L; return latch(g < k / x, g > 2 * k / x)
def llr(r, m1, m0, s): z = np.clip(r / s, -4, 4); a, b = m1 / s, m0 / s; return (z * (b - a) - (b * b - a * a) / 2).astype(np.float32)          # evidence of the day for "dead", in units of log odds
def cusum(r, m1, m0, h=3., hb=2., s=None):
    """sum of the evidence for dead since its best day; out at h. While out: sum of the evidence for alive; back at hb"""
    s = swing(r) if s is None else s; l = llr(r, m1, m0, s); N, T = r.shape; S = np.zeros(N); st = np.ones(N, bool); on = np.ones((N, T), bool)
    for t in range(T): S = np.maximum(0, np.where(st, S, S)); go = np.where(st, S > h, S > hb); S = np.where(go, 0, S); st = st ^ go; on[:, t] = st; S = S + np.where(st, l[:, t], -l[:, t])
    return on
def chance(r, m1, m0, die=.2, revive=.1, p0=.1, s=None, more=0.):
    """chance that the edge is dead, before each day: Bayes, a yearly chance to die and one to come back. more: extra evidence of the day"""
    s = swing(r) if s is None else s; l = llr(r, m1, m0, s) + more; a, b = 1 - np.exp(-die / 365), 1 - np.exp(-revive / 365); p = np.full(len(r), p0); P = np.empty(r.shape, np.float32)
    for t in range(r.shape[1]): P[:, t] = p; o = p / (1 - p) * np.exp(l[:, t]); q = o / (1 + o); p = np.clip(q * (1 - b) + (1 - q) * a, 1e-6, 1 - 1e-6)
    return P
def bayes(r, m1, m0, out=.6, back=.4, **k): P = chance(r, m1, m0, **k); return latch(P > out, P < back)
def level3(r, m1, m0, die=.2, revive=.1, top=2., out=.5, s=None, back=None):
    """the same with three levels: dead, planned, and top x planned (as tested). Out when the expected edge is under `out` of plan"""
    s = swing(r) if s is None else s; z = np.clip(r / s, -4, 4); mu = [m0, m1, m1 * top]; L = np.stack([z * (m / s) - (m / s) ** 2 / 2 for m in mu], 0); Q = np.array([[1 - revive, revive * .7, revive * .3], [die, 1 - die - .3, .3], [die, .3, 1 - die - .3]]) ; A = np.eye(3) + (Q - np.eye(3)) / 365; p = np.tile(np.array([.1, .6, .3])[:, None], (1, len(r))); E = np.empty(r.shape, np.float32); v = np.array([0, 1., top])[:, None]
    for t in range(r.shape[1]): E[:, t] = (p * v).sum(0); p = p * np.exp(L[:, :, t]); p /= p.sum(0); p = A.T @ p
    return latch(E < out, E > (back or out + .2))
