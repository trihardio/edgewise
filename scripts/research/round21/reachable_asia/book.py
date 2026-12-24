"""Long-only book simulator on (days x names) arrays. Positions drift; trades happen only on days with a print; costs per side are given per day and name.
A name that never prints again leaves at its last price times (1 - dead_loss)."""
import numpy as np


def book(P, traded, buy_cost, sell_cost, picks, dead_day, dead_loss, start=0):
    """P: split-adjusted prices, forward filled. picks: {signal day: [names] or {name: weight}}, filled at the NEXT day's close.
    dead_day[j]: last day with a print if the name is gone before the data ends, else -1.
    Returns daily net returns, turnover (one side, share of book) and trades (in, out, name, net return)."""
    T = len(P); ret = np.zeros(T); turn = np.zeros(T); w = {}; cash = 1.0; trades = []; want = None; fresh = False
    for t in range(start + 1, T):
        eq0 = cash + sum(x[0] for x in w.values())
        for j in list(w):
            v, v0, t0 = w[j]; a, b = P[t - 1, j], P[t, j]
            v = v * b / a if a > 0 and b > 0 else v
            if 0 <= dead_day[j] < t:
                v *= 1 - dead_loss[j]; cash += v; trades.append((t0, t, j, v / v0 - 1)); del w[j]
            else: w[j] = (v, v0, t0)
        eq = cash + sum(x[0] for x in w.values()); done = 0.0
        if t - 1 in picks:
            p = picks[t - 1]; want = {int(j): float(x) for j, x in p.items()} if isinstance(p, dict) else {int(j): 1 / len(p) for j in p}; fresh = True
        if want is not None:
            for j in list(w):  # sell what is no longer wanted; retried every day until it prints
                if j not in want and traded[t, j]:
                    v, v0, t0 = w.pop(j); cash += v * (1 - sell_cost[t, j]); done += v; trades.append((t0, t, j, v * (1 - sell_cost[t, j]) / v0 - 1))
            if fresh:
                for j, x in want.items():
                    if not traded[t, j] or 0 <= dead_day[j] <= t: continue
                    goal = eq * x
                    if j in w:  # resize only when far above target
                        v, v0, t0 = w[j]
                        if v > 1.5 * goal: d = v - goal; cash += d * (1 - sell_cost[t, j]); done += d; w[j] = (goal, v0 * goal / v, t0)
                        continue
                    goal = min(goal, cash)
                    if goal <= eq * x * .2: continue
                    w[j] = (goal * (1 - buy_cost[t, j]), goal, t); cash -= goal; done += goal
                fresh = False
        ret[t] = (cash + sum(x[0] for x in w.values())) / eq0 - 1; turn[t] = done / 2 / eq
    return ret, turn, trades


def stats(r, per=250):
    r = np.asarray(r, float); e = np.cumprod(1 + r); y = len(r) / per
    return dict(cagr=100 * (e[-1] ** (1 / y) - 1), sharpe=np.sqrt(per) * r.mean() / (r.std() + 1e-12), dd=100 * (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max())


if __name__ == "__main__":  # self-check: one name doubles and is sold at cost, one dies and loses half
    P = np.array([[1, 1.], [1, 1], [2, 1], [2, 1], [2, 1], [2, 1]]); tr = np.ones_like(P, bool); tr[3:, 1] = False; z = np.full_like(P, .01)
    r, tn, L = book(P, tr, z, z, {0: [0, 1], 3: []}, np.array([-1, 2]), np.array([.5, .5]))
    e = np.prod(1 + r); want = .5 * .99 * 2 * .99 + .5 * .99 * .5
    assert abs(e - want) < 1e-9 and len(L) == 2, (e, want, L); print("ok", e)
