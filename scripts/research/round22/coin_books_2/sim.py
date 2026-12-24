"""Hold engine of lab coin_books_2: one account, K overlapping parts, each part renewed every K days and otherwise left alone.

Row t of W is traded at t's fill price; ret/net run from t's fill to the next one. Every trade, resize, stop and forced exit pays `side`.
long/short: 'drift' = the part keeps its coins (winners grow), 'fix' = reset every day to the part's own weight (what the live books do)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RR = ME.parents[1]; ROOT = ME.parents[3]
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}


def sides(cols, meme=.01):
    """Cost a side: fee 0.05% + slippage 2 bps majors, 10 bps the rest, `meme` on memecoins (class list of round 16: CoinGecko's meme category)."""
    import importlib.util
    sys.path.insert(0, str(RR / "round16/p2_data")); q = importlib.util.spec_from_file_location("lib16", RR / "round16/p2_crypto/lib.py"); lib = importlib.util.module_from_spec(q); q.loader.exec_module(lib)
    c = [k.split(":")[-1] for k in cols]
    return np.array([5e-4 + (2e-4 if s in MAJ else meme if meme and lib.coin_class(s) == "meme" else 1e-3) for s in c])


def run(W, ret, net, alive, side, K=1, long="fix", short="fix", stop_s=None, stop_l=None, cap=None, band=0., k=1., detail=False, off=0):
    """stop_s: a short part is closed when its coin rose by this share since the part was made; stop_l: a long part when it fell by it. Daily checks, filled at the next fill.
    cap: a part never grows past cap x its starting size (trimmed back to it at the next fill). band: a net trade under this share of the account waits (K=1 only)."""
    T, N = W.shape; H = np.zeros((K, N)); H0 = np.zeros((K, N)); X = np.ones((K, N)); out = np.zeros(T); tn = np.zeros(T); gr = np.zeros(T); P = np.zeros((T, N), np.float32) if detail else None
    if K == 1 and band: H1 = np.zeros(N)
    for t in range(T):
        old = H.sum(0); s = (t + off) % K; n = H.copy()
        if long == "fix": n = np.where(H0 > 0, H0, n)
        if short == "fix": n = np.where(H0 < 0, H0, n)
        if cap: n = np.where(np.abs(n) > cap * np.abs(H0), H0 * cap, n)
        if stop_s is not None: hit = (H0 < 0) & (X > 1 + stop_s); n[hit] = 0; H0[hit] = 0
        if stop_l is not None: hit = (H0 > 0) & (X < 1 - stop_l); n[hit] = 0; H0[hit] = 0
        n[s] = W[t] / K; H0[s] = n[s]; X[s] = 1
        if not alive[t].all(): n[:, ~alive[t]] = 0; H0[:, ~alive[t]] = 0
        if band and K == 1:
            w = n[0]; go = (np.abs(w - old) > band) | ((np.abs(w) < 1e-9) & (old != 0)) | ~alive[t]; n[0] = np.where(go, w, old)
        new = n.sum(0); d = np.abs(new - old); c = k * (d * side).sum(); p = (new * net[t]).sum()
        out[t], tn[t], gr[t] = p - c, d.sum(), np.abs(new).sum()
        if detail: P[t] = new
        g = 1 + ret[t]; H = n * g / (1 + p - c); X = X * g
        if long == "fix" or short == "fix": H0 = H0 * 1.
    return (out, tn, gr, P) if detail else (out, tn, gr)


def st(x):
    x = pd.Series(x).dropna(); e = (1 + x).cumprod()
    return dict(cagr=100 * (e.iloc[-1] ** (365 / len(x)) - 1), sr=x.mean() / x.std() * 365 ** .5, dd=100 * (1 - e / np.maximum(e.cummax(), 1)).max(), vol=100 * x.std() * 365 ** .5)


def yr(x): return " ".join(f"{str(y)[2:]}:{100 * ((1 + g).prod() - 1):+.0f}" for y, g in x.groupby(x.index.year))


def line(nm, x, base=None, tn=None):
    s = st(x); m = f"{nm:34} {s['cagr']:6.1f}% sr {s['sr']:5.2f} dd {s['dd']:4.1f} v {s['vol']:4.1f}"
    if tn is not None: m += f" to {tn:.3f}"
    if base is not None:
        i = x.index.intersection(base.index); a, b = x[i], base[i]; q = a * b.std() / a.std(); d = q - b; m += f" | eqrisk {st(q)['cagr'] - st(b)['cagr']:+5.1f} t {d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0:+.1f}"
    print(m + " | " + yr(x), flush=True); return s


if __name__ == "__main__":      # self-check: a held long and a daily-reset short on made-up prices, by hand
    ret = np.array([[1., .5], [1., .5], [0, 0]]); al = np.ones_like(ret, bool); z = np.zeros(2); W = np.array([[.5, -.5]] * 3)
    a, tn, _ = run(W[:, :], ret, ret, al, z, K=3, long="drift", short="drift"); assert abs(a[0] - (.5 * 1 - .5 * .5) / 3) < 1e-12
    e = 1 + a[0]; h = np.array([.5 * 2, -.5 * 1.5]) / 3 / e + np.array([.5, -.5]) / 3; assert abs(a[1] - (h * [1, .5]).sum()) < 1e-12
    a, tn, _ = run(W, ret, ret, al, z); assert np.allclose(a[:2], .25) and np.allclose(tn[1], abs(.5 - 1 / 1.25) + abs(-.5 + .75 / 1.25)); print("sim ok")
