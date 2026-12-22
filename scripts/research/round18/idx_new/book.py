"""Monthly fundamentals book, long only. On the 10th session of a month rank the tier on facts from last month's exchange table; trade at the
NEXT session's close. Hold N names bought in equal slices of the account; a name leaves when it falls out of the top KEEP*N or the tier's
Rp 1 bn floor for good, never for a price move. Costs: 0.15% buy, 0.25% sell, one tick a side; `mult` scales all of it. No buy on a close
locked at the upper limit, no sale on a close locked at the lower limit (retried next session). A name with no price for 60 sessions is
written down by half and dropped."""
from xlib import *


def lock(m):
    R, prev, hi, lo = m["R"], m["prev"], m["high"], m["low"]; ch = R / prev - 1
    up = (R == hi) & (ch >= .095) & (hi >= lo); dn = (R == lo) & (ch <= -.066); nt = ~(m["volume"] > 0)
    return (up | nt).to_numpy(), (dn | nt).to_numpy()


def score(m, f, keys, tier):
    """Mean of percentile ranks inside the tier; a stock missing one of the facts is not ranked."""
    r = [f[k].where(m[tier]).rank(axis=1, pct=True) for k in keys]; s = sum(r) / len(r)
    return s


def rebalance_days(idx):
    """10th session of each month: the day last month's table is first used."""
    p = idx.to_period("M"); n = pd.Series(1, idx).groupby(p).cumsum(); return np.where(n == 10)[0]


def run(m, s, N=15, keep=2.0, mult=1.0, gate=None, start=None, expo=1.0):
    idx = m["TR"].index; TR = m["TR"].to_numpy(); R = m["R"].ffill().to_numpy(); tk = tick(R) / R; up, dn = lock(m); S = s.to_numpy()
    days = [d for d in rebalance_days(idx) if np.isfinite(S[d]).sum() >= 3 * N and (start is None or idx[d] >= start)]
    cash, pos, eq, trades = 1.0, {}, [], []; first = days[0]; want_sell, want_buy, traded = set(), [], 0.0; rset = set(days); g = None if gate is None else gate.to_numpy()
    for d in range(first, len(idx)):
        for j in list(pos):                                                      # mark
            p = pos[j]; v = TR[d, j]
            if np.isfinite(v): p["v"] = p["u"] * v
            else: cash += p["v"] * .5; trades.append((p["d"], d, j, .5 * p["v"] / p["c"] - 1)); del pos[j]
        for j in [j for j in want_sell if j in pos and not dn[d, j]]:
            p = pos.pop(j); net = p["v"] * (1 - mult * (SELL + tk[d, j])); cash += net; traded += p["v"]; trades.append((p["d"], d, j, net / p["c"] - 1)); want_sell.discard(j)
        E = cash + sum(p["v"] for p in pos.values())
        for j in list(want_buy):
            if len(pos) >= N or up[d, j] or j in pos: continue
            amt = min(cash, expo * E / N)
            if amt < .3 * expo * E / N: break
            pos[j] = dict(u=amt * (1 - mult * (BUY + tk[d, j])) / TR[d, j], v=amt * (1 - mult * (BUY + tk[d, j])), c=amt, d=d); cash -= amt; traded += amt; want_buy.remove(j)
        eq.append(cash + sum(p["v"] for p in pos.values()))
        if d in rset:                                                            # decide at the close, trade from the next session on
            row = S[d]; ok = np.where(np.isfinite(row))[0]; order = ok[np.argsort(-row[ok], kind="stable")]; top = set(order[:int(keep * N)])
            if g is not None and not g[d]: want_sell, want_buy = set(pos), []
            else: want_sell = {j for j in pos if j not in top}; want_buy = [j for j in order[:N] if j not in pos]
        elif want_buy and d - max(x for x in days if x <= d) > 5: want_buy = []  # an order not filled in five sessions lapses
    e = pd.Series(eq, idx[first:]);
    for j, p in pos.items(): trades.append((p["d"], len(idx) - 1, j, p["v"] / p["c"] - 1))
    t = pd.DataFrame(trades, columns=["i", "o", "j", "ret"]); t["day"] = idx[t.i]; t["exit"] = idx[t.o]; t["code"] = m["TR"].columns[t.j]
    yrs = len(e) / 245; e.attrs["turn"] = traded / yrs / e.mean()
    return e, t


def stats(e, t=None):
    r = e.pct_change().dropna(); dd = (e / e.cummax() - 1).min(); y = len(r) / 245
    d = dict(cagr=100 * (e.iloc[-1] ** (1 / y) - 1), sharpe=r.mean() / r.std() * 245 ** .5, dd=100 * dd)
    if t is not None: d |= dict(n_yr=len(t) / y, mean_tr=100 * t.ret.mean(), med_tr=100 * t.ret.median(), win=100 * (t.ret > 0).mean(), turn=e.attrs.get("turn"))
    return d


def tier_curve(m, tier, start):
    """The tier itself, equal weight, daily rebalanced, no cost: the bar a stock pick must beat."""
    r = m["ret"].where(m[tier].shift(2).fillna(False).astype(bool)).mean(axis=1); r = r[r.index >= start]; return (1 + r.fillna(0)).cumprod()
