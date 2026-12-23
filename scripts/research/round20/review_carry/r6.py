"""Final numbers. Reverse carry on the only stretch where OKX shows how much of the pool is lent (from 14 April 2026), the gap to the lab explained,
a hand check of one trade, and the corrected return files of both claims."""
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import rv

O, H = rv.O, "scripts/research/round20/review_carry/"
L0, L1 = rv.lend_table(False), rv.lend_table(True)
U80, UALL = sorted(set(L0) & set(rv.F)), sorted(set(L1) & set(rv.F))
P25, P26 = (1, 5, 5, 0., .005), (1, 5, 5, .5, .01)
say = lambda n, r: print(f"{n:58s}", rv.stats(r), "total %.2f" % (((1 + r).prod() - 1) * 100), flush=True)


def lab_open(A, L):
    """the lab's loan-market test: any hour of the last day at a ceiling shuts it, and the day's LOWEST rate must be above 6%, up to 8 days old"""
    o = {}
    for c in A["C"]:
        s = L[c].lend; hi = np.abs(s.to_numpy()[:, None] - np.array([1., 2., 3.65])).min(1) < .003
        a = pd.Series(hi, s.index).resample("D").max().reindex(rv.IDX).astype(float).ffill(limit=8).shift(1)
        b = s.resample("D").min().reindex(rv.IDX).ffill(limit=8).shift(1)
        o[c] = (a == 0) & (b / .85 > .06)
    B = dict(A); B["open"] = pd.DataFrame(o).to_numpy(float); return B


A0 = rv.build(L0, U80, true_rate=False, fresh=8)
fx = lambda A, **k: pd.concat([rv.run(A, *P25, **k)["2025"], rv.run(A, *P26, **k)["2026"]])
say("lab data, my reading of 'last rate'", fx(A0))
say("lab data, lab's reading (whole last day)", fx(lab_open(A0, L0)))
A = rv.build(L1, UALL)
t0 = "2026-04-14"
tb = pd.Series(rv.TB, rv.IDX)[t0:"2026-12-20"]
print("T-bills over the window %.2f" % (((1 + tb).prod() - 1) * 100))
for u in (None, .999, .97, .90):
    T = []
    r = rv.run(A, *P26, t0=t0, maxutil=u, trades=T); f = rv.frame(T, A)
    say(f"14 Apr-21 Dec 2026, lab's 2026 pick, pool under {u}", r); print("      trades", len(f), "won", int((f.net > 0).sum()), "mean net %.2f" % f.net.mean(), "best", f.nlargest(2, "net")[["coin", "a", "net"]].round(1).values.tolist())
    if u == .97: keep, ft = r, f
g = {p: rv.run(A, N=p[0], slots=p[1], hold=p[2], leave=p[3], buf=p[4], t0=t0, maxutil=.97) for p in rv.GRID}
q = pd.Series({p: rv.stats(r)["cagr"] for p, r in g.items()})
print("all 144 settings, pool under .97: a year min %.1f median %.1f max %.1f, share above T-bills %.2f" % (q.min(), q.median(), q.max(), (q > ((1 + tb).prod() ** (365 / len(tb)) - 1) * 100).mean()))
g = {p: rv.run(A, N=p[0], slots=p[1], hold=p[2], leave=p[3], buf=p[4], t0=t0) for p in rv.GRID}
q = pd.Series({p: rv.stats(r)["cagr"] for p, r in g.items()}); print("same without the pool test: min %.1f median %.1f max %.1f" % (q.min(), q.median(), q.max()))
# before April the pool cannot be seen; what the rate was doing at entry is the only hint
T = []; rv.run(A, *P25, trades=T); f = rv.frame(T, A); f = f[[pd.Timestamp(x) < pd.Timestamp(t0) for x in f.a]]
def move(c, a):
    x = L1[c].lend; a = pd.Timestamp(a, tz="UTC"); x = x[a - pd.Timedelta(hours=12): a]
    return np.nan if len(x) < 6 else float(x.iloc[-1] / x.iloc[0] - 1)
f["move"] = [move(c, a) for c, a in zip(f.coin, f.a)]; f["pnl"] = f.net * f.n0
f["k"] = np.where(f.move.isna(), "no hourly rate", np.where(f.move > .01, "rate rising", np.where(f.move < -.01, "rate falling", "flat")))
print("before 14 April, by what the loan rate did in the 12 hours before entry"); print(f.groupby("k").agg(n=("net", "size"), net=("net", "mean"), share=("pnl", lambda v: v.sum() / f.pnl.sum())).round(2).to_string())
# hand check: one trade straight from the raw stamps
h = ft.nlargest(1, "net").iloc[0]; a, b = (pd.Timestamp(x, tz="UTC") for x in (h.a, h.b)); c = A["C"].index(h.coin); i, j = rv.IDX.get_loc(a), rv.IDX.get_loc(b)
gap = ((A["Po"][j, c] - A["Po"][i, c]) - (A["So"][j, c] - A["So"][i, c])) / A["So"][i, c] * 100
print("hand check", h.coin, h.a, h.b, "gap %.3f against %.3f" % (gap, h.gap)); assert abs(gap - h.gap) < 1e-6
pd.DataFrame({"date": keep.index.date, "ret": keep.round(8).to_numpy()}).to_csv(H + "returns_reverse_carry_corrected.csv", index=False)
m = pd.read_pickle(O + "chain_feas.pkl")
pd.DataFrame({"date": m.index.date, "ret": m.round(8).to_numpy()}).to_csv(H + "returns_small_coin_carry_corrected.csv", index=False)
x = pd.read_csv(H + "returns_small_coin_carry_corrected.csv"); print("saved", len(x), x.date.iloc[0], x.date.iloc[-1], "cagr %.2f" % (((1 + x.ret).prod() ** (365 / len(x)) - 1) * 100))
