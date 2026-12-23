"""reverse_carry: the lab's borrow cost against OKX's own borrowing rate, the hindsight coin list, and the pool that is empty."""
import glob
import os
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import rv

O = rv.O
L0, L1 = rv.lend_table(False), rv.lend_table(True)
# when do the two rate fields part?
x = pd.concat([v.assign(c=c) for c, v in L1.items() if v.rate.notna().any()]).dropna()
d = (x.rate - x.lend).abs() > 1e-6
m = d.groupby(x.index.floor("D")).mean()["2026-03":"2026-05"]
print("first day with rate != lendingRate:", x.index[d].min(), "| share of hours by day", {str(k.date()): round(float(v), 2) for k, v in m.items() if 0 < v}.__repr__()[:260])
y = x["2026-04-15":]
print("since then borrower's rate over lab's (lend/.85): median x%.2f, by lab rate band" % (y.rate / (y.lend / .85)).median(),
      {str(k): round(float(v), 2) for k, v in (y.rate / (y.lend / .85)).groupby(pd.cut(y.lend, [0, .02, .05, .1, .3, 1, 5])).median().items()})
U80 = sorted(set(L0) & set(rv.F))
UALL = sorted(set(L1) & set(rv.F))
print("coins: lab", len(U80), "all lent today", len(UALL), flush=True)
A_lab = rv.build(L0, U80, true_rate=False, fresh=8)
A_80 = rv.build(L1, U80, true_rate=False)
A_80t = rv.build(L1, U80, true_rate=True)
A_all = rv.build(L1, UALL, true_rate=True)


def fixed(A, **k):
    a = rv.run(A, 1, 5, 5, 0., .005, **k)["2025"]
    b = rv.run(A, 1, 5, 5, .5, .01, **k)["2026"]
    return pd.concat([a, b])


def show(n, r):
    print(f"{n:52s}", rv.stats(r), "Q1 26 %.1f" % (((1 + r["2026-01":"2026-03"]).prod() - 1) * 100), "Apr-Dec 26 %.1f" % (((1 + r["2026-04":]).prod() - 1) * 100), "Dec %.2f" % (((1 + r["2026-12":]).prod() - 1) * 100), flush=True)


print("the lab's own picks")
show("1 lab data, lab borrow cost", fixed(A_lab))
show("2 + rates fetched for every signal day", fixed(A_80))
show("3 + borrower's rate as OKX charges it", fixed(A_80t))
show("4 + every coin OKX lends", fixed(A_all))
show("5 + pool not empty (lent under 97% since Apr 26)", fixed(A_all, maxutil=.97))
r5 = fixed(A_all, maxutil=.97)
print("my chain over", len(rv.GRID), "settings")
ch = {}
for n, A, k in (("1", A_lab, {}), ("3", A_80t, {}), ("4", A_all, {}), ("5", A_all, dict(maxutil=.97))):
    r, p, G = rv.chain(A, **k)
    ch[n] = r
    show("chain " + n, r)
    q = pd.Series({g: rv.stats(v["2025":])["cagr"] for g, v in G.items()})
    print("     picks", p, "| all settings 25-26 min %.1f median %.1f max %.1f" % (q.min(), q.median(), q.max()))
pd.to_pickle(ch, O + "rev_chain.pkl")
print("stresses on 5, lab's picks")
for n, k in {"2x fees and slippage": dict(side=.0104), "one day late": dict(lag=1), "no loan limit": dict(acct=None), "$50,000": dict(acct=5e4), "$5,000": dict(acct=5e3)}.items():
    show(n, fixed(A_all, maxutil=.97, **k))
T = []
rv.run(A_all, 1, 5, 5, 0., .005, maxutil=.97, trades=T)
T2 = []
rv.run(A_all, 1, 5, 5, .5, .01, maxutil=.97, trades=T2)
t = pd.concat([f[[z.year == y for z in f.b]] for f, y in ((rv.frame(T, A_all), 2025), (rv.frame(T2, A_all), 2026))])
t["usd"] = t.net * t.n0 / 100
t.to_pickle(O + "rev_trades.pkl")
print(len(t), "trades", t.coin.nunique(), "coins, entry days", t.a.nunique(), "won %.1f" % ((t.net > 0).mean() * 100), t[["net", "fund", "bor", "gap", "cost"]].mean().round(2).to_dict())
s = t.groupby("coin").usd.sum().sort_values(ascending=False)
print("share of profit", (s / s.sum()).head(6).round(2).to_dict(), "worst", (s / s.sum()).tail(3).round(2).to_dict())
for drop in (["BARD"], list(s.index[:3])):
    B = dict(A_all); j = [i for i, c in enumerate(B["C"]) if c not in drop]
    for z in list(B):
        if isinstance(B[z], np.ndarray): B[z] = B[z][..., j]
    B["C"] = [B["C"][i] for i in j]
    show("without " + ", ".join(drop), fixed(B, maxutil=.97))
out = [c for c in t.coin.unique() if c not in U80]
print("trades in coins outside the lab's 80:", int(t.coin.isin(out).sum()), "net each %.2f" % t[t.coin.isin(out)].net.mean())
