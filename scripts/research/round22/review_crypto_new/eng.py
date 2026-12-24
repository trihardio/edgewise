"""Reviewer's engine. Row t: weights decided on facts to t-1, filled at the 00:00 UTC open of day t, held to the next open."""
from pathlib import Path
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; D = H / "data"
z = np.load(D / "panel.npz", allow_pickle=False); idx = pd.DatetimeIndex(z["idx"]); cols = z["cols"]; N = len(cols); T = len(idx); gate = z["gate"]
o, h, c, q, f = (z[k].astype(float) for k in "ohcqf"); f = np.nan_to_num(f)
L, S, OI, LU, SU, LSR, TLA, TSA = (z[k].astype(float) for k in ["long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users", "lsr_account", "top_long_account", "top_short_account"])
cls = pd.read_csv(ROOT / "scripts/research/round20/statarb/data/coins.csv"); cls = cls[cls.exchange == "binance"].set_index("symbol").cls.to_dict()
meme = np.array([cls.get(s) == "meme" for s in cols]); major = np.isin(cols, ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"])
side = 5e-4 + np.where(major, 2e-4, np.where(meme, 1e-2, 1e-3))
alive = np.isfinite(c) & (np.nan_to_num(q) > 0)
nxt = np.vstack([o[1:], np.full((1, N), np.nan)]); ret = np.where(np.isfinite(nxt), nxt / o - 1, c / o - 1); ret = np.where(np.isfinite(ret), ret, 0)
lag = lambda x, k=1: np.vstack([np.full((k, x.shape[1]), np.nan), x[:-k]])
roll = lambda x, n, f="mean", mp=None: getattr(pd.DataFrame(x).rolling(n, min_periods=mp or max(1, int(np.ceil(.8 * n)))), f)().values
med = lag(pd.DataFrame(np.where(alive, q, np.nan)).rolling(30, min_periods=20).median().values)      # known at the open of t
age = lag(np.cumsum(alive, 0).astype(float)); live = np.isfinite(o)
base = np.where((med >= 2e6) & (age >= 60) & live, med, np.nan); vr = pd.DataFrame(base).rank(axis=1, ascending=False).values
rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).values
def uni(a=1, b=100): return (vr >= a) & (vr <= b)
def book(x, U, frac=.2, n=14):
    """x already lagged (known at the open of t). Mean of the last n daily books, gross 1 each."""
    x = np.where(U & np.isfinite(x), x, np.nan); r = pd.DataFrame(x).rank(axis=1).values; m = np.isfinite(x).sum(1, keepdims=True); k = np.floor(m * frac)
    w = np.where(r > m - k, 1., 0) - np.where(r <= k, 1., 0); w = np.nan_to_num(np.where(np.isfinite(x), w, 0)); w = w / np.maximum(np.abs(w).sum(1, keepdims=True), 1)
    if n > 1: w = pd.DataFrame(w).rolling(n, min_periods=1).sum().values / n
    return w
def sim(W, cost=1., drift=False, fund=True, a="2024-01-01", parts=False):
    """Constant weights. drift=True also charges the daily resizing back to the wished weight."""
    W = np.where(np.isfinite(o), W, 0.); W = np.nan_to_num(W); pw = np.vstack([np.zeros((1, N)), W[:-1]])
    pnl = W * (ret - (f if fund else 0)); g = pnl.sum(1)
    if drift: pr = np.vstack([np.zeros((1, N)), (W * (1 + ret))[:-1]]); pg = np.concatenate([[0], g[:-1]]); pw = pr / (1 + pg)[:, None]
    tc = np.abs(W - pw) * side * cost; r = pd.Series(g - tc.sum(1), idx)
    return (r[a:], (pnl - tc)[idx >= a]) if parts else r[a:]
def st(r):
    r = r.dropna(); r = r[:"2026-12-22"]; e = (1 + r).cumprod(); y = len(r) / 365.25; dd = (1 - e / e.cummax().clip(lower=1)).max()
    yr = " ".join(f"{k}:{((1 + g).prod() - 1) * 100:+.1f}" for k, g in r.groupby(r.index.year))
    return f"cagr {(e.iloc[-1] ** (1 / y) - 1) * 100:6.1f} sh {r.mean() / r.std() * 365 ** .5:5.2f} dd {dd * 100:5.1f} | {yr}"
