"""Daily book of filing-day picks. Decision on the evening of the filing (session a); buy at the close of a+1 (or its open), sell at the close H sessions later. Costs: measured half-spread + 0.05% a side.
At most n names, each 1/n of equity at entry; the best scores of the evening first; the rest of the money in `idle` (daily returns, 2 bps a side on what moves)."""
from evm import *
import functools
_C = {}
def rcol(q):
    if q not in _C:
        r = np.nan_to_num(np.array(arr("R")[:, q], "f8")); L_ = LAST[q]
        if END[q] == 2 and L_ < T - 1: r[L_ + 1] = -.5
        _C[q] = r
    return _C[q]
BIL = None
def tbill():
    global BIL
    if BIL is None: x = pd.read_csv(ME.parents[3] / "data/cache/learn/fundamentals/fred-DTB3.csv"); x = pd.Series(pd.to_numeric(x.iloc[:, 1], errors="coerce").values, pd.to_datetime(x.iloc[:, 0]).values.astype("datetime64[D]")).dropna(); BIL = np.nan_to_num(x.reindex(x.index.union(days)).ffill().shift(1).reindex(days).values) / 100 / 252     # 3-month bill, yesterday's rate
    return BIL
def book(k, sc, H=21, n=20, cost=1., idle=None, fill="close", d0=None, lev=1., stop=None, comm=.0005):
    """k: event indices allowed, sc: score for ordering. -> daily returns, invested share, trades [(event, in, out, net return)]"""
    d0 = d0 or int(np.searchsorted(yr, 2014)); by = {}
    for i in k: by.setdefault(int(a[i]) + 1, []).append(i)
    pos = {}; eq = 1.; cash = 1.; R_, inv = np.zeros(T), np.zeros(T); tr = []; held = set(); idv = 0.
    for t in range(d0, T):
        ir = idle[t] if idle is not None else 0.; cash += idv * ir; val = cash; out = []
        for q, p in pos.items():
            p["v"] *= 1 + rcol(q)[t]; val += p["v"]
            if t >= p["x"] or t > LAST[q] or (stop and p["v"] < p["c"] * (1 - stop)): out.append(q)
        for q in out:
            p = pos.pop(q); c = p["v"] * (hs[p["i"]] + comm) * cost if t <= LAST[q] else 0.; cash += p["v"] - c; val -= c; tr.append((p["i"], p["t"], t, (p["v"] - c) / (p["c"] * (1 + (hs[p["i"]] + comm) * cost)) - 1))
        for i in sorted(by.get(t, []), key=lambda i: -sc[i]):
            q = int(j[i])
            if q in pos or len(pos) >= n or t >= LAST[q] or t + 1 >= T: continue
            w = lev * val / n; c = w * (hs[i] + comm) * cost
            if cash < w + c and lev == 1.: w = max(cash - c, 0) / (1 + (hs[i] + comm) * cost); c = w * (hs[i] + comm) * cost
            if w < .2 * val / n: continue
            pos[q] = dict(v=w, c=w, t=t, x=t + H, i=i); cash -= w + c; val -= c
        ni = max(cash, 0) if idle is not None else 0.; ti = abs(ni - idv) * .0002 * cost if idle is not None and idle is not tbill() else 0.; idv = ni; cash -= ti; val -= ti
        if cash < 0: cash += cash * .06 / 252
        R_[t] = val / eq - 1; eq = val; inv[t] = 1 - cash / val
    return R_, inv, tr
def st(r, d0=None):
    d0 = d0 or int(np.searchsorted(yr, 2014)); x = r[d0:]; e_ = np.cumprod(1 + x); return dict(cagr=(e_[-1] ** (252 / len(x)) - 1) * 100, sh=x.mean() / x.std() * 252 ** .5, dd=(1 - e_ / np.maximum.accumulate(np.r_[1, e_])[1:]).max() * 100, yr={int(y): round((np.prod(1 + r[(yr == y)]) - 1) * 100) for y in np.unique(yr[d0:])})
@functools.lru_cache
def _b(): return etf("SPY"), etf("IWM")
def pr(nm_, r, inv, tr, d0=None):
    d0 = d0 or int(np.searchsorted(yr, 2014)); s = st(r, d0); S, I = _b(); A = np.c_[np.ones(T - d0), S[d0:], I[d0:]]; w = np.linalg.lstsq(A, r[d0:], rcond=None)[0]; z = r[d0:] - A @ w; al = w[0] * 25200; q = np.array([x[3] for x in tr]) if tr else np.zeros(1)
    print(f"{nm_:34s} {s['cagr']:6.1f}% sh {s['sh']:5.2f} dd {s['dd']:3.0f} alpha {al:5.1f} t {w[0] / z.std() * (T - d0) ** .5:4.1f} | in {inv[d0:].mean() * 100:3.0f}% n {len(q)} win {(q > 0).mean() * 100:.0f} avg {q.mean() * 100:.2f} | " + " ".join(map(str, s["yr"].values())), flush=True); return s
if __name__ == "__main__":
    p = np.load(D / "evm.npz"); ra, rf = rel(p["all21"]), rel(p["acct21"]); mx = rel(np.where(np.isfinite(ra) & np.isfinite(rf), np.nan_to_num(ra) + np.nan_to_num(rf), np.nan)); S, I = _b(); pr("SPY", S, S * 0, []); pr("IWM", I, I * 0, [])
    for sn, sc in (("all", ra), ("acct", rf), ("mix", mx)):
        for bn, lo, hi in (("50-300m", 5e7, 3e8), ("300m-2b", 3e8, 2e9), ("50m-2b", 5e7, 2e9)):
            for th in (.97, .99):
                k = np.flatnonzero((sc > th) & (mc >= lo) & (mc < hi) & (hs < .015) & (px >= 2))
                for n in (10, 25): pr(f"{sn} {bn} >{th} n{n} cash", *book(k, sc, 21, n, idle=tbill()))
