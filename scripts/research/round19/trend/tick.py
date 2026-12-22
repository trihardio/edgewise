"""Lottery tickets: equal small notional in every breakout of small perps, wide trail. Mean trade return by year (net of costs, funding)."""
from lab import *
import sys
M = Mkt(sys.argv[1]); rows = []
def go(**kw):
    kw = {**dict(maxpos=400, risk=1., cap=.005, gross=2., units=1, reg="none"), **kw}
    x, t, g = run(M, **kw); t["y"] = M.idx[np.minimum(t.in_.astype(int), len(M.idx) - 1)].year
    t["r"] = t.pnl / .005                                                # net return on the ticket
    y = t.groupby("y").r.agg(["mean", "size"])
    s = stat(x); rows.append((str(kw), s, years(x)))
    win = np.sort(t.r)[::-1]
    print({k: v for k, v in kw.items() if k in ("N", "k", "top", "bot", "flt", "reg", "age", "units")}, "n", len(t), "mean", round(t.r.mean() * 100, 1), "med", round(t.r.median() * 100, 1), "ex top1%", round(win[len(win) // 100:].mean() * 100, 1), "g", round(g[-700:].mean(), 2),
          " ".join(f"{str(a)[2:]}:{100 * b['mean']:+.0f}({int(b['size'])})" for a, b in y.iterrows()))
    return x, t
if __name__ == "__main__":
    for N in (20, 55):
        for k in (3., 5., 8., 12.): go(N=N, k=k, top=9999, flt="ath")
    for bot, top in ((0, 50), (50, 150), (150, 9999)): go(k=8., bot=bot, top=top, flt="ath")
    for a in (60, 120, 365): go(k=8., top=9999, flt="ath", age=a)
    for r in ("btc100", "both"): go(k=8., top=9999, flt="ath", reg=r)
    log("tickets ath " + sys.argv[1], rows)
