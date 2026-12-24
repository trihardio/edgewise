"""Own simulator with purchases at the open or the close, the 54-version January choice, and the IWM hedge."""
import numpy as np, pandas as pd, warnings; warnings.simplefilter("ignore")
from pathlib import Path
R19 = Path("../../round19/us_factory/data"); z = np.load(R19 / "meta.npz"); days, LAST, SRC, END, YS, ciks = (z[k] for k in ("days", "LAST", "SRC", "END", "YS", "ciks")); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
b = pd.read_csv("../../../../data/cache/learn/fundamentals/fred-DTB3.csv"); b = pd.Series(pd.to_numeric(b.iloc[:, 1], errors="coerce").values, pd.to_datetime(b.iloc[:, 0])).dropna(); bill = b.reindex(pd.to_datetime(days), method="ffill").values / 100; TB = np.r_[0, bill[:-1] * np.diff(days).astype(int) / 365]
def panel():
    R = np.array(np.load(R19 / "R.npy", mmap_mode="r")); u = np.flatnonzero((END == 2) & (LAST < T - 1)); R[LAST[u] + 1, u] = -.5; return R
def book(R, j, i, eo, score, hc, H, n, idle=TB, start="2014-01-01"):
    """buy on day i at open (eo = open/close, finite) or close (nan); 1/n of equity; best score first; sell at close i+H; hc = cost a side"""
    s0 = np.searchsorted(days, np.datetime64(start)); by = {}
    for k in np.lexsort((-score, i)): by.setdefault(int(i[k]), []).append(k)
    cash, eq, pos, out, inv, tr = 1., 1., {}, np.zeros(T), np.zeros(T), []
    def buy(ks, t, at_open):
        nonlocal cash
        for k in ks:
            if len(pos) < n and all(j[k] != j[q] for q in pos):
                e = cash + sum(p[0] for p in pos.values()); v = min(e / n, cash)
                if v > e / n * .2: cash -= v; pos[k] = [v * (1 - hc[k]) * (1 / eo[k] if at_open else 1), t + H, v, e]
    for t in range(s0, T):
        cash *= 1 + idle[t]; td = by.get(t, [])
        for k in list(pos): pos[k][0] *= 1 + R[t, j[k]]
        buy([k for k in td if np.isfinite(eo[k])], t, True)
        for k in [k for k in pos if t >= pos[k][1]]: v, _, v0, e = pos.pop(k); cash += v * (1 - hc[k]); tr.append((k, v * (1 - hc[k]) / v0 - 1, v0 / e))
        buy([k for k in td if not np.isfinite(eo[k])], t, False)
        e = cash + sum(p[0] for p in pos.values()); out[t] = e / eq - 1; eq = e; inv[t] = 1 - cash / e
    return out, inv, tr
def stats(r, a="2016-01-01"):
    m = days >= np.datetime64(a); x, y = r[m], yr[m]; c = np.cumprod(1 + x); n = len(x) / 252; by = {int(q): float(np.prod(1 + x[y == q]) - 1) for q in np.unique(y)}; best = max(by, key=by.get); w = x[y != best]
    return dict(cagr=100 * (c[-1] ** (1 / n) - 1), sharpe=x.mean() / x.std() * 252 ** .5, sx=(x - TB[m]).mean() / x.std() * 252 ** .5, dd=100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max(), wo=100 * (np.prod(1 + w) ** (252 / len(w)) - 1), years={k: round(100 * v) for k, v in by.items()})
def show(nm, r, **k): s = stats(r, **k); print(f"{nm}: {s['cagr']:.1f}% Sh {s['sharpe']:.2f} (xs {s['sx']:.2f}) DD {s['dd']:.0f} w/o best {s['wo']:.1f} |", " ".join(f"{y % 100}:{v}" for y, v in s["years"].items()), flush=True); return s
def rank250(v, t):   # share of the filings of the 250 sessions BEFORE this one that score lower
    o = np.full(len(v), np.nan); k = np.flatnonzero(np.isfinite(v)); k = k[np.argsort(t[k], kind="stable")]; tt, vv = t[k], v[k]
    for d in np.unique(tt):
        a, b, c = np.searchsorted(tt, d - 250), np.searchsorted(tt, d), np.searchsorted(tt, d, side="right"); w = np.sort(vv[a:b])
        if len(w) > 500: o[k[b:c]] = (np.searchsorted(w, vv[b:c]) + np.searchsorted(w, vv[b:c], side="right")) / 2 / len(w)
    return o
BANDS = {"50-300": (5e7, 3e8), "300-2000": (3e8, 2e9), "50-2000": (5e7, 2e9)}
VER = [(b, c, H, n) for b in BANDS for c in (.97, .98, .99) for H in (10, 21, 42) for n in (10, 20)]; SIMPLE = VER.index(("50-300", .98, 21, 20))
def grid(R, j, i, eo, sc, hc, mc, base):
    M, I, TR = np.zeros((54, T)), np.zeros((54, T)), []
    for q, (b, c, H, n) in enumerate(VER):
        lo, hi = BANDS[b]; k = np.flatnonzero(base & (mc >= lo) & (mc < hi) & (sc > c)); M[q], I[q], t = book(R, j[k], i[k], eo[k], sc[k], hc[k], H, n); TR.append([(k[a], b_, c_) for a, b_, c_ in t])
    return M, I, TR
def pick(M, y0=2014, top=5): return {Y: np.argsort(-(M[:, (yr >= y0) & (yr < Y)].mean(1) / M[:, (yr >= y0) & (yr < Y)].std(1)))[:top] for Y in range(2016, 2027)}
def chain(M, C=None):
    C = C or pick(M); o = np.zeros(T)
    for Y, k in C.items(): o[yr == Y] = M[k][:, yr == Y].mean(0)
    return o
def hedges(iwm, spy):
    """the 11 weights, known at the close of the day before"""
    cs = lambda r: np.cumsum(np.log1p(r)); g = cs(iwm) - cs(spy); lv = np.exp(cs(iwm)); ma = pd.Series(lv).rolling(200).mean().values; sig = [np.ones(T, bool)] + [np.r_[np.zeros(w, bool), g[w:] < g[:-w]] for w in (21, 63, 126)] + [lv < ma]
    W = [np.zeros(T)] + [h * s for h in (.5, 1.) for s in sig]; return [np.r_[0, w[:-1]] for w in W]
HN = ["never"] + [f"{h} {s}" for h in ("50%", "100%") for s in ("always", "trail21", "trail63", "trail126", "<200d")]
def hedge_chain(r, inv, iwm, spy, fee=.0005, borrow=.003, y0=2015):
    """short held from close to close against the invested share of the evening before; reset daily, pays for every change"""
    B = []; iv = np.r_[0, inv[:-1]]
    for w in hedges(iwm, spy): h = w * iv; drift = np.r_[0, h[:-1] * (1 + iwm[:-1])]; B.append(r - h * iwm - np.abs(h - drift) * fee - h * borrow / 252)
    B = np.array(B); o = r.copy(); C = {}
    for Y in range(2016, 2027): m = (yr >= y0) & (yr < Y); C[Y] = int(np.argmax(B[:, m].mean(1) / B[:, m].std(1))); o[yr == Y] = B[C[Y], yr == Y]
    return o, C, B
if __name__ == "__main__":
    R = np.zeros((T, 1), "f4"); R[1100:1112, 0] = .01; r, _, t = book(R, np.array([0]), np.array([1099]), np.array([np.nan]), np.ones(1), np.array([.01]), 10, 1, np.zeros(T)); assert abs(np.prod(1 + r) - .99 * 1.01 ** 10 * .99) < 1e-5 and len(t) == 1
    r, _, t = book(R, np.array([0]), np.array([1099]), np.array([.9]), np.ones(1), np.array([.01]), 10, 1, np.zeros(T)); assert abs(np.prod(1 + r) - .99 / .9 * 1.01 ** 10 * .99) < 1e-5; print("ok")
