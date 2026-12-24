"""Shared pieces of the review: my simulator, table, yearly choice, hedge, statistics."""
import ctypes, numpy as np, pandas as pd, warnings; from pathlib import Path; warnings.simplefilter("ignore")
H_ = Path(__file__).resolve().parent; RS = H_.parents[1]; ROOT = H_.parents[3]; UF = RS / "round19/us_factory/data"; RV = RS / "round21/review_filing_drift_2/data"; LAB = H_.parent / "us_books_2"
z = np.load(UF / "meta.npz"); days, LAST, SRC, END, YS, ciks = (z[k] for k in ("days", "LAST", "SRC", "END", "YS", "ciks")); T, N = len(days), len(ciks); yr = days.astype("datetime64[Y]").astype(int) + 1970
b = pd.read_csv(ROOT / "data/cache/learn/fundamentals/fred-DTB3.csv"); b = pd.Series(pd.to_numeric(b.iloc[:, 1], errors="coerce").values, pd.to_datetime(b.iloc[:, 0])).dropna(); bill = b.reindex(pd.to_datetime(days), method="ffill").values / 100; TB = np.r_[0, bill[:-1] * np.diff(days).astype(int) / 365]
_l = ctypes.CDLL(str(H_ / "data/sim.so")); _p = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t)); S0 = int(np.searchsorted(days, np.datetime64("2014-01-01")))
def panel():
    R = np.array(np.load(UF / "R.npy", mmap_mode="r")); u = np.flatnonzero((END == 2) & (LAST < T - 1)); R[LAST[u] + 1, u] = -.5; return np.ascontiguousarray(R)
def sim(R, i, j, eo, hc, H, n, idle=None, s0=S0):
    idle = TB if idle is None else idle; m = len(i); a = [np.ascontiguousarray(i, "i4"), np.ascontiguousarray(j, "i4"), np.ascontiguousarray(eo, "f8"), np.ascontiguousarray(hc, "f8"), np.ascontiguousarray(idle, "f8")]
    r, v, k, x = np.zeros(T), np.zeros(T), np.zeros(m + 1, "i4"), np.zeros(m + 1)
    nt = _l.sim(T, R.shape[1], _p(R, ctypes.c_float), m, _p(a[0], ctypes.c_int), _p(a[1], ctypes.c_int), _p(a[2], ctypes.c_double), _p(a[3], ctypes.c_double), H, n, _p(a[4], ctypes.c_double), s0, _p(r, ctypes.c_double), _p(v, ctypes.c_double), _p(k, ctypes.c_int), _p(x, ctypes.c_double)); return r, v, k[:nt].copy(), x[:nt].copy()
BANDS = ((5e7, 3e8), (3e8, 2e9), (5e7, 2e9)); VER = [(b, c, H, n) for b in range(3) for c in (.97, .98, .99) for H in (10, 21, 42) for n in (10, 20)]; SIMPLE = VER.index((0, .98, 21, 20))
def grid(R, E, keep=None, cost=1., oc=.001):
    """E: dict i, j, eo, hc, sc, mc, ok; oc = worse opening price"""
    ok = E["ok"] if keep is None else E["ok"] & keep; M, I, TR = np.zeros((54, T)), np.zeros((54, T)), None
    for q, (b_, c, H, n) in enumerate(VER):
        k = np.flatnonzero(ok & (E["sc"] > c) & (E["mc"] >= BANDS[b_][0]) & (E["mc"] < BANDS[b_][1])); k = k[np.lexsort((-E["sc"][k], E["i"][k]))]
        M[q], I[q], t, x = sim(R, E["i"][k], E["j"][k], E["eo"][k] * (1 + oc * cost), E["hc"][k] * cost, H, n)
        if q == SIMPLE: TR = (k[t], x)
    return M, I, TR
sh = lambda x: x.mean() / x.std() if x.std() > 0 else -9
def pick(M, top=5, y0=2014): return {Y: np.argsort([-sh(m[(yr >= y0) & (yr < Y)]) for m in M])[:top] for Y in range(2015, 2027)}
def chain(M, C):
    o = np.zeros(T)
    for Y, k in C.items(): o[yr == Y] = M[k][:, yr == Y].mean(0)
    return o
def limit_chain(Ms, Is):
    """choice of limit and versions, each January, from the chained-by-past Sharpe: for each limit the best five versions so far; the limit whose five did best"""
    o, v, ch = np.zeros(T), np.zeros(T), {}
    for Y in range(2015, 2027):
        p = (yr >= 2014) & (yr < Y); best = max(Ms, key=lambda L: sh(Ms[L][np.argsort([-sh(m[p]) for m in Ms[L]])[:5]][:, p].mean(0))); k = np.argsort([-sh(m[p]) for m in Ms[best]])[:5]; o[yr == Y] = Ms[best][k][:, yr == Y].mean(0); v[yr == Y] = Is[best][k][:, yr == Y].mean(0); ch[Y] = best
    return o, v, ch
_q = np.load(RV / "ev.npz"); iwm, iwo, spy = _q["iwm"], _q["iwo"], _q["spy"]
def hedged(r, inv, borrow=.015, fee=.0005):
    """IWM short against last evening's invested share; 11 forms, best past Sharpe each January; also returns the plain full hedge"""
    cs = lambda x: np.cumsum(np.log1p(x)); g = cs(iwm) - cs(spy); lv = np.exp(cs(iwm)); ma = pd.Series(lv).rolling(200).mean().values; sig = [np.ones(T)] + [np.r_[np.zeros(w), (g[w:] < g[:-w]) * 1.] for w in (21, 63, 126)] + [(lv < ma) * 1.]
    B = [r]
    for h in (.5, 1.):
        for s in sig: w = np.r_[0, (h * s * inv)[:-1]]; dr = np.r_[0, w[:-1] * (1 + iwm[:-1])]; B.append(r - w * iwm - abs(w - dr) * fee - w * borrow / 252)
    B = np.array(B); o = r.copy(); C = {}
    for Y in range(2016, 2027): m = (yr >= 2015) & (yr < Y); C[Y] = int(np.argmax([sh(x[m]) for x in B])); o[yr == Y] = B[C[Y], yr == Y]
    return o, B[6], C
def stats(r, a="2016-01-01", e="2027-01-01"):
    m = (days >= np.datetime64(a)) & (days < np.datetime64(e)); x, y, t = r[m], yr[m], TB[m]; c = np.cumprod(1 + x); n = len(x) / 252; by = {int(q): float(np.prod(1 + x[y == q]) - 1) for q in np.unique(y)}; bb = max(by, key=by.get); w = x[y != bb]
    return dict(cagr=100 * (c[-1] ** (1 / n) - 1), sharpe=sh(x) * 252 ** .5, sx=sh(x - t) * 252 ** .5, dd=100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max(), wo=100 * (np.prod(1 + w) ** (252 / len(w)) - 1), years=by)
def show(nm, r, **k): s = stats(r, **k); print(f"{nm}: {s['cagr']:.1f}% Sh {s['sharpe']:.2f} (xs {s['sx']:.2f}) DD {s['dd']:.0f} wo {s['wo']:.1f} |", " ".join(f"{100 * v:.0f}" for v in s["years"].values()), flush=True); return s
def diff(nm, a, b, m=None):
    m = yr >= 2016 if m is None else m; d = (a - b)[m]; k = a[m].std() / b[m].std(); mo = pd.Series(d).groupby(days[m].astype("datetime64[M]").astype(int)).sum(); e = ((a - TB)[m] / a[m].std() - (b - TB)[m] / b[m].std()) * b[m].std(); y = pd.Series(d).groupby(yr[m]).sum()
    print(f"   {nm}: {d.mean() * 25200:+.1f} a year, t {sh(d) * len(d) ** .5:.2f}, monthly t {sh(mo.values) * len(mo) ** .5:.2f}, years up {(y > 0).sum()}/{len(y)}; equal risk {e.mean() * 25200:+.1f} t {sh(e) * len(e) ** .5:.2f}", flush=True)
def releases():
    """per column: sorted first tradable sessions (open) after each 8-K 2.02, with the acceptance time"""
    import duckdb; k = duckdb.sql(f"select j, et from '{RS}/round20/us_text/data/k8.parquet' where items like '%2.02%' order by j, et").df(); et = k.et.values.astype("datetime64[s]"); d = et.astype("datetime64[D]"); s = np.searchsorted(days, d); mn = (et - d).astype(int) / 60; on = (s < T) & (days[np.minimum(s, T - 1)] == d); fs = np.where(on & (mn >= 570), s + 1, s); return k.j.values, fs, et
def age(j, i, look=63):
    J, F, _ = releases(); key = np.sort(J * 10000 + F); b = np.searchsorted(key, j * 10000 + i, side="right") - 1; ok = (b >= 0) & (key[np.maximum(b, 0)] // 10000 == j); a = np.where(ok, i - key[np.maximum(b, 0)] % 10000, 9999); return np.where(a <= look, a, -1)   # -1: none found
if __name__ == "__main__":
    R = np.zeros((T, 1), "f4"); R[1300:1312, 0] = .01; r, v, k, x = sim(R, np.array([1299]), np.array([0]), np.array([np.nan]), np.array([.01]), 10, 1, np.zeros(T)); assert abs(np.prod(1 + r) - .99 ** 2 * 1.01 ** 10) < 1e-5 and len(k) == 1
    r, v, k, x = sim(R, np.array([1299]), np.array([0]), np.array([.9]), np.array([.01]), 10, 1, np.zeros(T)); assert abs(np.prod(1 + r) - .99 ** 2 / .9 * 1.01 ** 10) < 1e-5; print("ok", days[[0, -1]], S0)
