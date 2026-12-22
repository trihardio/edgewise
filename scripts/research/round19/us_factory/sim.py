"""Portfolio simulator for issuer events: buy at the recorded fill, hold h sessions, equal slots, no stacking in one stock, cooldown after a trigger. Daily returns after costs."""
from lib import *
def cost_side(f):
    if SPREAD: return .0005 + np.maximum(_half(f), f.hs.fillna(f.hs.median()).values)
    return .0005 + _half(f)
def _half(f):
    """one side: 0.05% fee plus half-spread by size and turnover"""
    return np.select([(f.mc < 1e8) | (f.dv20 < 5e5), (f.mc < 3e8) | (f.dv20 < 2e6), (f.mc < 1e9) | (f.dv20 < 1e7)], [.005, .0025, .001], .0003)
def cool(x, n=10):
    keep = []; last = {}
    for j, k in zip(x.j.values, x.k.values): keep.append(k - last.get(j, -999) >= n); last[j] = k if keep[-1] else last[j]
    return x[keep]
RT = None; SPREAD = False   # SPREAD: charge the half-spread measured from each stock's own prices when it is wider
def sim(x, h, slots=10, cap=None, mult=1.0, rank=None, a=0, b=None, lev=1.0, late=False, detail=False):
    """x: events sorted by k (entry day x.ent). Each new trade gets equity/slots (or cap); when a day has more events than free slots the higher `rank` wins."""
    global RT
    if RT is None: RT = terminal(R)
    b = b or T; cap = cap or 1 / slots; x = x[(x[f"x{h}"] > 0) & (x.ent >= a) & (x.ent < b)]; x = x.assign(rk=-(x[rank] if rank else x.val30 / x.mc.fillna(1e12))).sort_values(["ent", "rk"], kind="stable")
    cs = cost_side(x) * mult; pnl = np.zeros(T); eq = 1.0; op = []; tr = []; E = np.ones(T); expo = np.zeros(T); it = 0; ent, j_, xx, io = x.ent.values, x.j.values, x[f"x{h}"].values, x.isopen.values
    for t in range(a, b):
        g = 0.0; keep = []; w = 0.0; n0 = len(op); held = {p[1] for p in op}   # an open fill cannot use the slot, or the cash, of a position sold at that day's close
        for p in op:   # value, stock, exit day, cost
            r = RT[t, p[1]]; d = p[0] * r; p[0] += d; g += d; w += p[0]
            if t >= p[2]: g -= p[0] * p[3]; tr.append((p[4], p[1], t, p[0] * (1 - p[3]) / p[5] - 1))
            else: keep.append(p)
        op = keep; inv = w
        while it < len(ent) and ent[it] == t:
            j = j_[it]; size = min(cap * eq, max(0, lev * eq - inv))
            if n0 < slots and j not in held and size > .3 * cap * eq:
                g0 = 1 / O[t, j] if io[it] and not late else 1.0; v = size * (1 - cs[it]); v2 = v * g0; g += v2 - size; op.append([v2, j, xx[it], cs[it], t, size]); held.add(j); inv += v2; w += v2; n0 += 1
            it += 1
        pnl[t] = g / eq; eq += g; E[t] = eq; expo[t] = w / eq
    s = pd.Series(pnl[a:b], pd.DatetimeIndex(days[a:b])); return (s, pd.DataFrame(tr, columns=["ent", "j", "ex", "ret"]), expo[a:b]) if detail else s
def stats(s):
    s = s.fillna(0); n = len(s) / 252; q = (1 + s).cumprod(); return dict(cagr=float(round(100 * (q.iloc[-1] ** (1 / n) - 1), 1)), sh=float(round(s.mean() / max(s.std(), 1e-9) * 252 ** .5, 2)), dd=float(round(100 * (q / q.cummax() - 1).min(), 1)))
def by_year(s): return {int(y): round(100 * ((1 + v).prod() - 1), 1) for y, v in s.groupby(s.index.year)}
