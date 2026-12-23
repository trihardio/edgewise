"""Own book simulator and summary numbers."""
import numpy as np, pandas as pd
from pathlib import Path
H0 = Path(__file__).resolve().parent; R19 = H0 / "../../round19/us_factory/data"
z = np.load(R19 / "meta.npz"); days, LAST, SRC, END, YS, ciks = (z[k] for k in ("days", "LAST", "SRC", "END", "YS", "ciks")); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970
b = pd.read_csv(H0 / "../../../../data/cache/learn/fundamentals/fred-DTB3.csv"); b = pd.Series(pd.to_numeric(b.iloc[:, 1], errors="coerce").values, pd.to_datetime(b.iloc[:, 0])).dropna(); bill = b.reindex(pd.to_datetime(days), method="ffill").values / 100; TB = np.r_[0, bill[:-1] * np.diff(days).astype(int) / 365]
def panel():
    R = np.load(R19 / "R.npy", mmap_mode="r"); R = np.array(R); u = np.flatnonzero((END == 2) & (LAST < T - 1)); R[LAST[u] + 1, u] = -.5; return R
def book(R, j, i, score, hc, H, n, start="2014-01-01", idle=TB, stop=T):
    """buy at close i, 1/n of equity, best score first, at most n names; sell at close i+H; hc = cost a side. Returns daily returns and the trades taken"""
    s0 = np.searchsorted(days, np.datetime64(start)); by = {}
    for k in np.lexsort((-score, i)): by.setdefault(int(i[k]), []).append(k)
    cash, eq, pos, out, tr, inv = 1., 1., {}, np.zeros(T), [], np.zeros(T)
    for t in range(s0, stop):
        cash *= 1 + idle[t]
        for k in pos: pos[k][0] *= 1 + R[t, j[k]]
        for k in [k for k in pos if t >= pos[k][1]]: v, _, v0 = pos.pop(k); cash += v * (1 - hc[k]); tr.append((k, v * (1 - hc[k]) / v0 - 1, v0 / eq))
        for k in by.get(t, []):
            if len(pos) < n and all(j[k] != j[q] for q in pos):
                e = cash + sum(p[0] for p in pos.values()); v = min(e / n, cash)
                if v > e / n * .2: cash -= v; pos[k] = [v * (1 - hc[k]), t + H, v]
        e = cash + sum(p[0] for p in pos.values()); out[t] = e / eq - 1; eq = e; inv[t] = 1 - cash / e
    return out, tr, inv
def stats(r, a="2016-01-01", z_="2026-12-22"):
    m = (days >= np.datetime64(a)) & (days < np.datetime64(z_)); x, y = r[m], yr[m]; c = np.cumprod(1 + x); n = len(x) / 252; by = {int(q): float(np.prod(1 + x[y == q]) - 1) for q in np.unique(y)}; best = max(by, key=by.get); w = x[y != best]; ex = x - TB[m]
    return dict(cagr=100 * (c[-1] ** (1 / n) - 1), sharpe=x.mean() / x.std() * 252 ** .5, sharpe_x=ex.mean() / x.std() * 252 ** .5, dd=100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max(), wo_best=100 * (np.prod(1 + w) ** (252 / len(w)) - 1), years={k: round(100 * v) for k, v in by.items()})
def show(nm, r, **k): s = stats(r, **k); print(f"{nm}: {s['cagr']:.1f}% a year, Sharpe {s['sharpe']:.2f} (over bills {s['sharpe_x']:.2f}), DD {s['dd']:.0f}%, w/o best {s['wo_best']:.1f}%", " ".join(f"{y % 100}:{v}" for y, v in s["years"].items()), flush=True); return s
if __name__ == "__main__":   # self-check: one trade, known arithmetic
    R = np.zeros((T, 1), "f4"); R[1100:1110, 0] = .01; r, tr, _ = book(R, np.array([0]), np.array([1099]), np.array([1.]), np.array([.01]), 10, 1, start=str(days[1090]), idle=np.zeros(T)); assert abs(np.prod(1 + r) - .99 * 1.01 ** 10 * .99) < 1e-5 and len(tr) == 1; print("ok")
