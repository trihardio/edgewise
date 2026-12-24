"""US event books as one account. Each January's five (or twenty) best versions of a book open their lots in ONE account: a lot is 1/(slots x versions) of the
account on the day it is bought, keeps its shares until its day of sale, and lots of last year's versions run off by themselves.
The files under review average the versions' daily returns: every pot is refilled to equal size each night, and on 1 January the money moves into the
new versions' running positions for free."""
import sys

sys.dont_write_bytecode = True
from common import *

sys.path.insert(0, str(R22 / "review_us_books_2"))
import base as B

T, yr, days, TB, PAD = B.T, B.yr, B.days, B.TB, 60
DAYS = pd.DatetimeIndex(days)


def lots(R1, i, j, eo, hc, H, n, idle1, s0=B.S0):
    """The trades version (H, n) really makes, from the reviewer's own simulator. 60 empty days are added at the end, so that running lots are listed too."""
    m, c = len(i), B.ctypes
    a = [np.ascontiguousarray(i, "i4"), np.ascontiguousarray(j, "i4"), np.ascontiguousarray(eo, "f8"), np.ascontiguousarray(hc, "f8")]
    r, v, k, x = np.zeros(T + PAD), np.zeros(T + PAD), np.zeros(m + 1, "i4"), np.zeros(m + 1)
    nt = B._l.sim(T + PAD, R1.shape[1], B._p(R1, c.c_float), m, B._p(a[0], c.c_int), B._p(a[1], c.c_int), B._p(a[2], c.c_double), B._p(a[3], c.c_double), H, n,
                  B._p(idle1, c.c_double), s0, B._p(r, c.c_double), B._p(v, c.c_double), B._p(k, c.c_int), B._p(x, c.c_double))
    return k[:nt].copy(), r[:T], v[:T]


def one(L, R, idle, s0=B.S0):
    """L: arrays i (day bought), j, eo (open/close, nan = bought at the close), hc, H, w (share of the account). Returns daily return and invested share."""
    o = np.argsort(L["i"], kind="stable")
    L = {k: np.asarray(v)[o] for k, v in L.items()}
    first = np.searchsorted(L["i"], np.arange(T + 1))
    isop = np.isfinite(L["eo"])
    cash, E = 1., 1.
    J, V, X, C = np.zeros(0, int), np.zeros(0), np.zeros(0, int), np.zeros(0)
    ret, inv, short = np.zeros(T), np.zeros(T), 0
    for t in range(s0, T):
        cash *= 1 + idle[t]
        q = np.arange(first[t], first[t + 1])
        new = []
        for part in (True, False):
            if not part:
                V = V * (1 + R[t, J])
                if new:
                    J, V, X, C = (np.concatenate([a, b]) for a, b in zip((J, V, X, C), new))
                out = X <= t
                cash += (V[out] * (1 - C[out])).sum()
                J, V, X, C = (a[~out] for a in (J, V, X, C))
            k = q[isop[q] == part]
            if len(k):
                want = L["w"][k] * (cash + V.sum())
                f = min(1., max(cash, 0) / want.sum())
                short += f < .999
                x = want * f
                cash -= x.sum()
                got = (L["j"][k], x * (1 - L["hc"][k]) * (1 / L["eo"][k] if part else 1), t + L["H"][k], L["hc"][k])
                if part:
                    new = got
                else:
                    J, V, X, C = (np.concatenate([a, b]) for a, b in zip((J, V, X, C), got))
        E1 = cash + V.sum()
        ret[t], inv[t], E = E1 / E - 1, V.sum() / E1, E1
    one.short = short
    return ret, inv


def report(name, old, new, pot, year, a="2016", file=None):
    s = lambda x: pd.Series(x, DAYS)[a:]
    show(f"{name}: mean of pots (delivered)", s(old))
    show(f"{name}: pots evened out each January only", s(year))
    show(f"{name}: pots never refilled", s(pot)) if pot is not None else None
    show(f"{name}: ONE ACCOUNT", s(new))
    g = (s(new) - s(old)).abs()
    print("   largest daily difference in points", (100 * g.nlargest(2)).round(2).rename(lambda d: str(d.date())).to_dict(), "correlation", round(float(s(new).corr(s(old))), 4), "| days with too little cash", one.short)
    if file:
        save(file, s(new))


def january(M, C, years):
    """The chosen pots of each year start it with equal money and are then left alone."""
    X, o = pd.DataFrame(M.T, DAYS), np.zeros(T)
    for Y in years:
        m = yr == Y
        o[m] = pots(X.loc[m, list(C[Y])]).to_numpy()
    return o
