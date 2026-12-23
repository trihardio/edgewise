"""Daily book from month-end target weights. Signal = evening of month-end session t; trade at the close of t+1; weights drift until the next trade."""
from lib import *
_b = np.load(D / "base.npz"); tt = _b["t"]; HS = _b["hs"].copy(); MC = _b["mc"]; PX = _b["p"]
def _hs():
    """half-spread for each month x stock: measured (Abdi-Ranaldo), floor 2 bps, cap 3%; a stock without highs and lows gets 1.5x the median of its size group that month"""
    lm = np.log10(np.where(MC > 0, MC, np.nan)); out = np.full(HS.shape, np.nan, "f4"); g = np.clip(np.nan_to_num((lm - 7.5) * 2, nan=0), 0, 7).astype(int)
    for m in range(len(tt)):
        for k in range(8):
            u = g[m] == k; v = HS[m, u]; med = np.nanmedian(v) if np.isfinite(v).sum() > 10 else [.02, .012, .008, .005, .003, .002, .0012, .0006][k]; out[m, u] = np.where(np.isfinite(v), v, 1.5 * med)
    return np.clip(out, .0002, .03)
_R = arr("R"); LASTS = {}
def cols(js):
    r = np.array(_R[:, js], "f8")
    for q, j in enumerate(js):
        if END[j] == 2 and LAST[j] < T - 1: r[LAST[j] + 1, q] = -.5       # a last print with no sign of a deal: half is lost
    return np.nan_to_num(r)
hsf = None
def book(W, cost=1.0, comm=.0005, borrow=.01, every=1, hedge=None, hedge_w=None, m0=0, fin=0.0):
    """W: {month index: (js, w)}. Returns daily net return, daily turnover, gross. hedge: daily return of an ETF held at -hedge_w x stock gross (cost .5 bp a side on its change)."""
    global hsf
    if hsf is None: hsf = _hs()
    ms = sorted(W); js = np.unique(np.concatenate([W[m][0] for m in ms])); r = cols(js); pos = {j: q for q, j in enumerate(js)}; ret, trn, gr = np.zeros(T), np.zeros(T), np.zeros(T); cur = np.zeros(len(js))
    for n, m in enumerate(ms):
        a = tt[m] + 1; b = tt[ms[n + 1]] + 1 if n + 1 < len(ms) else T - 1
        if a >= T: break
        tgt = np.zeros(len(js)); tgt[[pos[j] for j in W[m][0]]] = W[m][1]; tr = np.abs(tgt - cur); c = (tr * (comm + hsf[m, js])).sum() * cost; ret[a] -= c; trn[a] = tr.sum()
        g = np.cumprod(1 + r[a + 1:b + 1], axis=0) if b > a else np.ones((0, len(js)))
        if len(g):
            v = np.vstack([tgt, tgt * g]); cash = 1 - tgt.sum(); eq = cash + v.sum(1); d = eq[1:] / eq[:-1] - 1; sh = -np.minimum(v[:-1], 0).sum(1) / eq[:-1]; ret[a + 1:b + 1] += d - sh * borrow / 252; gr[a + 1:b + 1] = np.abs(v[:-1]).sum(1) / eq[:-1]; cur = v[-1] / eq[-1]
        else: cur = tgt
    return ret, trn, gr
def stats(r, a=0, b=T, rf=None):
    r = r[a:b]; r = r[np.flatnonzero(r)[0]:] if (r != 0).any() else r; e = np.cumprod(1 + r); y = len(r) / 252; return dict(cagr=(e[-1] ** (1 / y) - 1) * 100, sh=r.mean() / r.std() * 252 ** .5, vol=r.std() * 252 ** .5 * 100, dd=(1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max() * 100)
def years(r, y0=2011): return {int(y): round(float(np.prod(1 + r[yr == y]) - 1) * 100, 1) for y in range(y0, 2027)}
def line(nm, r, a=0): s = stats(r, a); return f"{nm:26s} {s['cagr']:6.1f}% sh {s['sh']:5.2f} vol {s['vol']:4.1f} dd {s['dd']:4.0f} | " + " ".join(f"{v:.0f}" for v in years(r, int(yr[a])).values())
if __name__ == "__main__":
    a = int(np.searchsorted(days, np.datetime64("2012-01-01")))
    for s in ("SPY", "IWM", "MDY", "IJR", "BIL"):
        try: print(line(s, np.where(np.arange(T) >= a, etf(s), 0), a))
        except Exception as e: print(s, repr(e)[:100])
    u = (PX >= 3) & (MC >= 1e8) & (MC < 1e10) & (_b["stale"] <= 3) & (_b["n60"] > 30); ms = np.flatnonzero(yr[tt] >= 2012)
    for lo, hi in ((1e8, 1e10), (1e8, 5e8), (5e8, 2e9), (2e9, 1e10)):
        W = {m: (np.flatnonzero(u[m] & (MC[m] >= lo) & (MC[m] < hi)),) for m in ms[:-1]}; W = {m: (x[0], np.full(len(x[0]), 1 / len(x[0]))) for m, x in W.items()}
        for c in (0, 1): r, tr, g = book(W, cost=c); print(line(f"EW {lo:.0e}-{hi:.0e} c{c}", r, a), "turn/yr", round(tr[a:].sum() / 15, 1), flush=True)
