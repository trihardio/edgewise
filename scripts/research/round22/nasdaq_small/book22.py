"""Daily event book. Buys at the open (or close) of session `ent`, equal slots, sells at a later close; pays half-spread + 0.05% a side; an unexplained last print loses half the day after; idle money earns 3-month bills. Optional short IWM against the invested part."""
from lib22 import *
HSX = np.load(W / "HS.npy", mmap_mode="r"); HSM = np.load(W / "hsmed.npy"); SPY, IWM = B["SPY"], B["IWM"]
def tbill():
    """yesterday's 3-month bill rate (FRED), as a daily return"""
    x = pd.read_csv(RS.parents[1] / "data/cache/learn/fundamentals/fred-DTB3.csv"); x = pd.Series(pd.to_numeric(x.iloc[:, 1], errors="coerce").values, pd.to_datetime(x.iloc[:, 0]).values.astype("datetime64[D]")).dropna(); return np.nan_to_num(x.reindex(x.index.union(days)).ffill().shift(1).reindex(days).values) / 100 / 252
TB = tbill()
def spread(j, k, mc):
    """charged half-spread, known the evening before session k"""
    g = np.clip(((np.log10(np.maximum(mc, 1e6)) - 7) * 4), 0, 14).astype(int); m = HSM[k - 1, g]; h = np.array([HSX[a - 1, b] for a, b in zip(k, j)], "f8"); return np.where(np.isfinite(h), np.maximum(h, m), 1.5 * m)
_rc = {}
def rcol(j):
    if j not in _rc:
        r = np.array(R[:, j], "f8"); r = np.nan_to_num(r); r[LAST[j] + 1:] = 0
        if END[j] == 2 and LAST[j] < T - 1 and not ENDOK[j]: r[LAST[j] + 1] = -.5
        _rc[j] = np.maximum(r, -.99)
    return _rc[j]
D0 = int(np.searchsorted(yr, 2014))
def book(e, H=42, n=20, cost=1., oc=1., comm=.0005, d0=D0, idle=None, veto=None, lev=1.):
    """e: DataFrame j, ent, io, hs, sc (higher first). veto(j, t) True on evening t: sold at the next close. Returns net daily return, invested share, trades"""
    idle = TB if idle is None else idle; J, Ent, Io, Hs, Sc = e.j.values, e.ent.values, e.io.values, e.hs.values, e.sc.values; by = {}
    for i in np.lexsort((-Sc, Ent)): by.setdefault((int(Ent[i]), bool(Io[i])), []).append(i)
    pos = {}; cash = val = eq = 1.; R_, inv = np.zeros(T), np.zeros(T); tr = []; idv = 0.
    def buy(t, o):
        nonlocal cash, val
        for i in by.get((t, o), []):
            q = int(J[i])
            if q in pos or len(pos) >= n or t >= LAST[q] or t + 1 >= T: continue
            u = (Hs[i] * (oc if o else 1) + comm) * cost; w = min(lev * val / n, max(cash, 0) / (1 + u))
            if w < .2 * val / n: continue
            g = 1 / float(O[t, q]) if o else 1.; pos[q] = dict(v=w * g, c=w, u=u, t=t, x=t + H - 1, i=i, new=o); cash -= w * (1 + u); val += w * (g - 1) - w * u
    for t in range(d0, T):
        cash += idv * idle[t]; val = cash + sum(p["v"] for p in pos.values()); buy(t, True); out = []
        for q, p in pos.items():
            if not p["new"]: g = p["v"] * rcol(q)[t]; p["v"] += g; val += g      # a fill at the open already sits at the day's close (g above)
            p["new"] = False
            if t >= p["x"] or t > LAST[q] or (veto is not None and veto(q, t - 1)): out.append(q)
        for q in out:
            p = pos.pop(q); c = p["v"] * (Hs[p["i"]] + comm) * cost if t <= LAST[q] else 0.; cash += p["v"] - c; val -= c; tr.append((p["i"], q, p["t"], t, (p["v"] - c) / (p["c"] * (1 + p["u"])) - 1))
        buy(t, False); idv = max(cash, 0); R_[t] = val / eq - 1; eq = val; inv[t] = 1 - cash / val
    return R_, inv, pd.DataFrame(tr, columns=["i", "j", "t0", "t1", "ret"])
def st(r, a=None, b=None):
    r = r[a or int(np.searchsorted(yr, 2016)):b]; q = np.cumprod(1 + r); n = len(r) / 252; return dict(cagr=100 * (q[-1] ** (1 / n) - 1), sh=r.mean() / (r.std() + 1e-12) * 252 ** .5, dd=100 * (1 - (q / np.maximum.accumulate(np.r_[1, q])[1:]).min()))
def years(r, y0=2016): return " ".join(f"{100 * (np.prod(1 + r[yr == y]) - 1):.0f}" for y in range(y0, 2027))
def line(nm, r, inv=None, a=None): s = st(r, a); print(f"{nm[:46]:46s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:3.0f} {'' if inv is None else 'inv %.2f' % inv[a or int(np.searchsorted(yr, 2016)):].mean()} | {years(r)}", flush=True)
def hedged(r, inv, w=1.):
    """short w x the invested share of the evening before in IWM; 0.5 bp a side on changes, borrow 0.5% a year"""
    h = w * np.r_[0, inv[:-1]]; return r - h * IWM - .00005 * np.abs(np.diff(h, prepend=0)) - h * .005 / 252
