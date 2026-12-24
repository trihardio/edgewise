"""Crash Net as one account. A lot is w of the account on its entry day; a = its profit up to the next 00:00, b = the rest, both as shares of the account
of the entry day. The files under review add b to the next day's return as if the pot were still its old size. The 12 versions on paper come first."""
import itertools
import sys

sys.dont_write_bytecode = True
from common import *

sys.path[:0] = [str(R22 / "review_paper_gap"), str(RS / "round20/review_statarb")]


def one(A, B):
    """A[d], B[d]: profit of day d's lots on day d and on day d+1, as shares of the account at the start of day d."""
    E, out = np.ones(len(A) + 1), np.zeros(len(A))
    for d in range(len(A)):
        pnl = E[d] * A[d] + (E[d - 1] * B[d - 1] if d else 0)
        out[d], E[d + 1] = pnl / E[d], E[d] + pnl
    return out


def mine():
    """The reviewer's own rebuild."""
    import cn_sim as S
    K = S.Book()
    ix, cut = S.DAYS.tz_localize(None), slice("2021", "2026-11-30")

    def parts(g, wait):
        ms, h, k, tg, six = g
        e = np.flatnonzero((K.rk <= k) & np.isin(K.m, ms))
        x, a, b, _ = (v[e] for v in K.o[h, tg])
        if six:
            u = pd.DataFrame({"t": K.bar[e], "c": K.symi[e]}).drop_duplicates().groupby("t").size()
            few = u.reindex(K.bar[e]).to_numpy() < 6
            x, a, b = (np.where(few, p[e], q) for p, q in zip(K.next, (x, a, b)))
        end = x + wait * (K.first[e] < 1 + 4 * h)
        busy, keep = {}, np.zeros(len(e), bool)
        for i, (sl, t, xx) in enumerate(zip(K.slot[e].tolist(), K.bar[e].tolist(), end.tolist())):
            if busy.get(sl, -1) <= t:
                keep[i], busy[sl] = True, t + xx
        w = 1 / (k * len(ms))
        return [w * np.bincount(K.day[e[keep]], v[keep], S.N)[:S.N] for v in (a, b)]

    for name, grid, wait, out in (("12, place free at once", S.TWELVE, 0, "crash_net_twelve"), ("12, place free a bar later (live)", S.TWELVE, 1, "crash_net_twelve_as_live"),
                                  ("384", S.GRID, 0, "crash_net_384_reviewer")):
        P = [parts(g, wait) for g in grid]
        X = pd.DataFrame({i: a + np.r_[0, b[:-1]] for i, (a, b) in enumerate(P)}, index=ix)[cut]
        A, B = (sum(v) / len(grid) for v in zip(*P))
        old = X.mean(axis=1)
        if name == "384":
            f = read(R22 / "review_paper_gap/returns_crash_net_all384_own.csv")
            print("reviewer's file rebuilt, largest daily gap", float(np.abs(old.to_numpy() - f.to_numpy()).max()))
        show(f"{name}: mean of pots", old)
        n = show(f"{name}: ONE ACCOUNT", pd.Series(one(A, B), ix)[cut])
        show(f"{name}: pots refilled monthly", pots(X, "M"))
        show(f"{name}: pots never refilled", pots(X))
        g = (n - old).abs()
        print("   largest daily difference in points", (100 * g.nlargest(3)).round(3).rename(lambda d: str(d.date())).to_dict(), "| largest day of one pot %", round(100 * float(X.max().max()), 1))
        save(out, n)


def lab():
    """The delivered file: the mean of the round 20 reviewer's 384 versions with orders one bar late."""
    import c3_sim as C
    keys = list(itertools.product(C.SETS, C.HS, [20, 40, 100], [1, 0], [0, 1]))
    e, R, T = C.load("ev_0.001_1.parquet"), np.zeros(C.ND), np.zeros(C.ND)
    for k in keys:
        r, t = C.sim(e, *k, trades=True)
        R += r / len(keys)
        T += np.bincount(t.ts.to_numpy() // 86400 - C.D0, (t.w * t.ret).to_numpy(), C.ND)[:C.ND] / len(keys)
    A, B = np.zeros(C.ND), np.zeros(C.ND)              # R[d] = A[d] + B[d-1] and T[d] = A[d] + B[d]
    for d in range(C.ND):
        A[d] = R[d] - (B[d - 1] if d else 0)
        B[d] = T[d] - A[d]
    B[np.abs(B) < 1e-12] = 0
    on = C.idx >= "2021-01-01"
    f = read(R22 / "paper_gap/returns_crash_net_average.csv")
    print("lab file rebuilt, largest daily gap", float(np.abs(R[on] - f.to_numpy()).max()), "versions", len(keys))
    show("384, delivered file: mean of pots", f)
    save("crash_net_384", show("384, delivered file: ONE ACCOUNT", pd.Series(one(A, B), C.idx)[on]))


mine()
lab()
