"""The book to hand over: ensemble score `grand`, 54 versions (band x cut x holding x slots), rolling January choice from 2016, and every stress on the same chain."""
import evbook as B; from roll import *
SC = np.load(D / "scores.npz"); GR = SC["grand"]; SPY_ = etf("SPY"); IWM_ = etf("IWM"); d0 = int(np.searchsorted(yr, 2016))
def grid(sc, cost=1., idle=None, delay=0, extra=None, seed=None):
    G, nm_, tr_ = [], [], []; a0 = B.a.copy(); B.a[:] = a0 + delay
    for bn in BANDS:
        for th in (.97, .98, .99):
            k = picks(sc, bn, th); k = k if extra is None else k[extra[k]]
            for H in (10, 21, 42):
                for n in (10, 20): r, inv, tr = book(k, sc, H, n, cost=cost, idle=tbill() if idle is None else idle); G.append(r); nm_.append(f"{bn} >{th} H{H} n{n}"); tr_.append(tr)
    B.a[:] = a0; return np.array(G), nm_, tr_
def full(r, t): s = st(r, d0); w = [v for v in s["yr"].values()]; x = np.array(w); nb = (np.prod(1 + np.delete(x, x.argmax()) / 100) ** (1 / (len(x) - 1)) - 1) * 100; pr(t + f" (w/o best {nb:.0f}%)", r, r * 0, [], d0); return s
if __name__ == "__main__":
    pr("SPY", SPY_, SPY_ * 0, [], d0); pr("IWM", IWM_, IWM_ * 0, [], d0)
    G, nm_, tr_ = grid(GR); np.savez(D / "final_grid.npz", G=G, names=np.array(nm_)); C5 = {}
    for by in ("sh", "gr"):
        for top in (1, 5): r, ch = roll(G, nm_, by, top); full(r, f"chain {by} top{top}"); C5[by, top] = (r, ch)
    print({y: v for y, v in C5["sh", 5][1].items() if y in (2016, 2021, 2026)})
    for t, kw in (("2x costs", dict(cost=2.)), ("3x costs", dict(cost=3.)), ("1 day late", dict(delay=1)), ("$5+", dict(extra=px >= 5)), ("traded $250k+ a day", dict(extra=dv >= 2.5e5)), ("traded $1m+ a day", dict(extra=dv >= 1e6)), ("idle money in SPY", dict(idle=SPY_)), ("only Yahoo names", dict(extra=SRC[j] == 1))):
        g, n_, _ = grid(GR, **kw); full(roll(g, n_, "sh", 5)[0], t)
