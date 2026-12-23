"""Closed-end fund base: reviewer's repaired panel + its walk-forward forecasts (round 19). Builds the slot books with their
daily weights, so hedges can be put on the funds really held -> data/cef_books.npz"""
import sys, pathlib, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data"; R19 = H.parents[1] / "round19"
sys.path.insert(0, str(R19 / "review_wildcard"))

def st(s):
    s = s.dropna(); e = (1 + s).cumprod(); y = len(s) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), vol=round(100 * s.std() * 252 ** .5, 1), sr=round(s.mean() / s.std() * 252 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
def yrs(s): return " ".join(f"{str(y)[2:]}:{100*v:+.0f}" for y, v in ((1 + s).groupby(s.index.year).prod() - 1).items())
def show(n, s, a="2006"): print(f"{n:34}", *(f"{k} {v}" for k, v in st(s[a:]).items()), "| 16+", *(f"{st(s['2016':])[k]}" for k in ("cagr", "sr", "dd")), "| 23+", *(f"{st(s['2023':])[k]}" for k in ("cagr", "sr", "dd")), flush=True)

def book(S, R, C, K, lam, s0, delay=1, mult=1.0):
    """K slots, signal of close t-delay traded at close t. Returns net daily return, end-of-day fund weights, cost drag."""
    T, N = S.shape; hold = np.full(K, -1); val = np.full(K, 1.0 / K); out = np.zeros(T); W = np.zeros((T, N), "f4"); cd = np.zeros(T)
    for t in range(s0, T):
        v0 = val.sum(); m = hold >= 0; val[m] *= 1 + R[t, hold[m]]
        row, cq = S[t - delay], C[t - delay]
        f = np.where(np.isfinite(row) & np.isfinite(cq), row, -np.inf); f2 = f.copy(); f2[hold[hold >= 0]] = -np.inf
        cand = [j for j in np.argsort(-f2)[:K] if f2[j] > -np.inf]
        for k in sorted(range(K), key=lambda k: f[hold[k]] if hold[k] >= 0 else -np.inf):
            if not cand: break
            h, j = hold[k], cand[0]; ch = 0.0 if h < 0 else (cq[h] if np.isfinite(cq[h]) else .01)
            if h < 0 or f[h] == -np.inf or f[j] - f[h] > lam * (ch + cq[j]):
                c = (ch + cq[j]) * mult; cd[t] += val[k] * c / v0; val[k] *= 1 - c; hold[k] = j; cand.pop(0)
        out[t] = val.sum() / v0 - 1; m = hold >= 0; np.add.at(W[t], hold[m], val[m] / val.sum())
    return out, W, cd

if __name__ == "__main__":
    from load import load
    d = load(); q = pd.read_pickle(R19 / "review_wildcard/data/pred.pkl"); P, r, disc, elig = q["P"], q["r"], q["disc"], q["elig"]
    h, l, lc = np.log(d["high"]), np.log(d["low"]), np.log(d["close"]); eta = (h + l) / 2
    s2 = (4 * (lc - eta) * (lc - eta.shift(-1))).shift(1).rolling(250, min_periods=60).mean()
    cost = .0005 + np.maximum(np.sqrt(s2.clip(lower=0)), .01 / d["close"]).clip(upper=.02) / 2
    ix = r.index; s0 = ix.searchsorted(pd.Timestamp("2003-01-01")); R = np.nan_to_num(r.to_numpy()); C = cost.to_numpy()
    navr = ((d["nav"] + d["div"].fillna(0)) / d["nav"].shift() - 1).clip(-.3, .3)
    fm = (disc.rolling(60, min_periods=40).mean() - disc - .2 * disc).where(elig)
    out = {}
    for nm, S, K, lam in [("mix10", P["mix"], 10, 2), ("mix20", P["mix"], 20, 2), ("lin10", P["lin5"], 10, 1.5), ("lin20", P["lin5"], 20, 2), ("frm10", fm / 2, 10, 2), ("frm20", fm / 2, 20, 2)]:
        x, W, cd = book(S.where(elig).to_numpy(), R, C, K, lam, s0); show(nm, pd.Series(x, ix)); print("   cost a year %.1f%%" % (100 * cd[s0:].mean() * 252)); out[nm + "_x"] = x; out[nm + "_W"] = W
    np.savez_compressed(D / "cef_books.npz", days=ix.values.astype("datetime64[D]"), syms=np.array(r.columns, str), **out)
    np.savez_compressed(D / "cef_panel.npz", days=ix.values.astype("datetime64[D]"), syms=np.array(r.columns, str), R=R.astype("f4"), C=C.astype("f4"), navr=navr.to_numpy("f4"), disc=disc.to_numpy("f4"), elig=elig.to_numpy(), mix=P["mix"].to_numpy("f4"), lin5=P["lin5"].to_numpy("f4"), fm=fm.to_numpy("f4"), px=d["close"].to_numpy("f4"), dv=(d["close"] * d["volume"]).to_numpy("f4"))
