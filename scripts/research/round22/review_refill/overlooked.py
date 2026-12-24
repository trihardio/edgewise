"""Overlooked Results: five of 72 versions a year, as one account. The reviewer's book() (lib.py), with all chosen versions sharing one purse."""
import sys

sys.dont_write_bytecode = True
from common import *

sys.path.insert(0, str(R22 / "review_nasdaq_small"))
from run5 import A0, BILL, S0, T, days, grid, hedge, lib, roll, yr

PL, PH = lib.PL, lib.PH                                 # run5 swaps in the paths with the dead companies

DAYS = pd.DatetimeIndex(days)
D = R22 / "review_nasdaq_small/data"
t, z = pd.read_parquet(D / "t6.parquet"), np.load(D / "repaired_labfacts.npz")
sc = t.sc.to_numpy()
E1, K, J, LAST, UN, ROW = (t[c].to_numpy() for c in ("e1", "k", "j", "last", "unex", "row"))
COST = (t.s.to_numpy() + .0005)


def queue(v):
    cap, jp, rk, sl, ho = grid[v]
    s = np.flatnonzero(((t.cap < cap) & (t.jump > np.log(1 + jp)) & (sc > rk)).to_numpy() & (E1 >= 0))
    s = s[np.lexsort((-np.nan_to_num(sc)[s], E1[s]))]
    return s, E1[s], sl, ho


def account(buy, start):
    """buy[year] = versions that may open lots in it. A version keeps its own slots and never holds a company twice; the money is one purse."""
    Q = {v: queue(v) for vs in buy.values() for v in vs}
    nv = {y: len(vs) for y, vs in buy.items()}
    ptr = {v: np.searchsorted(Q[v][1], start) for v in Q}
    cash, eq, pos, ret, inv = 1., 1., {}, np.zeros(T), np.zeros(T)
    slots = {v: {} for v in Q}                          # what the version would hold if it ran alone all the time: decides whether a slot is free
    for d in range(start, T):
        cash *= 1 + BILL[d]
        val = 0.
        for key in list(pos):
            i, v0, a, tgt = pos[key]
            off, L, hs = d - K[i], PL[ROW[i]], PH[ROW[i]]
            x = v0 * np.exp(L[min(off, len(L) - 1)] - L[a - K[i]])
            if d > LAST[i]:
                x *= .5 if UN[i] else 1.
            if d > LAST[i] or (d >= tgt and (hs[min(off, len(L) - 1)] or d >= tgt + 10)):
                cash += x * (1 - COST[i])
                del pos[key]
            else:
                val += x
        for v in Q:
            s, en, sl, ho = Q[v]
            for j, (i, a, tgt) in list(slots[v].items()):
                hs = PH[ROW[i]]
                if d > LAST[i] or (d >= tgt and (hs[min(d - K[i], len(hs) - 1)] or d >= tgt + 10)):
                    del slots[v][j]
            while ptr[v] < len(s) and en[ptr[v]] == d:
                i = s[ptr[v]]
                ptr[v] += 1
                if J[i] in slots[v] or len(slots[v]) >= sl:
                    continue
                slots[v][J[i]] = (i, d, d + ho)
                y = yr[d]
                if y in buy and v in buy[y]:
                    x = min((cash + val) / sl / nv[y], cash)
                    if x > 0:
                        cash -= x
                        x *= 1 - COST[i]
                        pos[v, J[i]] = (i, x, d, d + ho)
                        val += x
        e = cash + val
        ret[d], inv[d], eq = e / eq - 1, val / e, e
    return ret, inv


A, HB = z["a"], z["b"]                                  # the 72 versions, plain and hedged; the choice is made on the plain ones
old, ch = roll(A)
ch = {y: list(u) for y, u in ch.items()}
oh, _ = roll(A, B2=HB)
print("gap to the reviewer's files", float(np.abs(old - z["r"]).max()), float(np.abs(oh - z["h"]).max()))
r1, _ = account({y: [5] for y in range(2015, 2027)}, S0)
print("one version: largest daily gap to the reviewer's book", float(np.abs(r1 - A[5])[S0:].max()))
r, v = account(ch | {2015: ch[2016]}, S0)                # 2015 only fills the account, so that January 2016 starts with running lots, as the delivered file does
x = hedge(r, v)
for name, o, n, M, f in (("plain", old, r, A, "overlooked_results"), ("hedged", oh, x, HB, "overlooked_results_hedged")):
    y = np.zeros(T)
    for Y, u in ch.items():
        y[yr == Y] = pots(pd.DataFrame(M[u][:, yr == Y].T, DAYS[yr == Y])).to_numpy()
    s = lambda q: pd.Series(q, DAYS[-len(q):])[DAYS[A0]:]
    show(f"{name}: mean of pots (delivered)", s(o)); show(f"{name}: pots evened out each January only", s(y)); show(f"{name}: ONE ACCOUNT", s(n))
    print("   correlation", round(float(s(o).corr(s(n))), 4))
    save(f, s(n))
