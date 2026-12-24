"""Reviewer's own rule and account, from the claim text only. Rows are fill days t: the signal is the value that closed at t 00:00, the trade is at t 04:00 UTC."""
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; RS = ROOT / "scripts/research"; sys.path.insert(0, str(ROOT / "src"))
from lemma.forwardtest.crash_net import meme
Z = np.load(H / "data/panel.npz"); days, grid, C = pd.DatetimeIndex(Z["days"]), pd.DatetimeIndex(Z["grid"]), [str(c) for c in Z["coins"]]
n, k = len(days), len(C); M = Z["M"]; F = np.nan_to_num(Z["F"].astype(float)); bare = lambda s: re.sub(r"^(1000000|100000|10000|1000|1M)(?=[A-Z0-9])", "", s[:-4])
COST = np.array([5e-4 + (1e-2 if meme(c) else 2e-4 if c in ("BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT") else 1e-3) for c in C])

def prices(late=0, hour=4):
    """return from `hour` of day t to the same hour of t+1 (last price when the coin stops trading), and whether it could be traded at t"""
    o = Z["O"].astype(float); P = pd.DataFrame(o, grid).ffill()
    last, lt = Z["last"], pd.DatetimeIndex(Z["last_t"])                           # a dead coin closes at the close of its last hourly bar
    for j in np.flatnonzero(np.isfinite(last)): P.iloc[grid > lt[j], j] = last[j]
    i = pd.Series(range(len(grid)), grid).reindex(days + pd.Timedelta(hours=hour)).to_numpy(); r, can = np.zeros((n, k)), np.zeros((n, k), bool); P = P.to_numpy()
    for t in range(n - 1):
        a, b = int(i[t]), int(i[t + 1]); can[t] = o[a] > 0; r[t] = np.where(P[a] > 0, P[b] / P[a] - 1, 0)
    return np.nan_to_num(r), can
R1, CAN = prices()
rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()
val = lambda key, late=0: np.log(pd.DataFrame(Z[key].astype(float))).shift(1 + late)        # row t holds the value of UTC day t-1

def facts(ex, mask=None, late=0):
    m = (M if mask is None else M & mask) & CAN; a, b, c = (val(f"{ex}_{q}", late) for q in ("ttp", "tta", "ls")); out = {}
    for w in (1, 3, 7):
        l, s = (rk(np.where(m, x.rolling(w, min_periods=1).mean(), np.nan)) for x in (a - c, a - b)); out |= {("lean", w): l, ("size", w): s, ("both", w): rk(l + s)}
    return out

def book(sig, c, band, h, s0=0, most=20):
    """best c long, worst c short, half the account a side, kept until they leave c + band; mean of the last h daily books"""
    q = rk(sig); W = np.zeros((n, k)); L = S = np.zeros(k, bool); N = np.isfinite(q).sum(1)
    for t in range(s0, n):
        if N[t] < most: L = S = np.zeros(k, bool); continue
        L = (q[t] > 1 - c) | (L & (q[t] > 1 - c - band)); S = (q[t] <= c) | (S & (q[t] <= c + band)); W[t] = .5 * L / max(L.sum(), 1) - .5 * S / max(S.sum(), 1)
    return pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy() if h > 1 else W

def all243(sig, s0=0):
    return sum(book(sig[f], c, b, h, s0) for f in sig for c in (.1, .2, .3) for b in (0, .1, .2) for h in (1, 3, 7)) / 243

def flags(borrow=1.0, ahead=30, jump=.05, late=0):
    """bool fill day x coin: no long. Loan: daily mean of any of the last 3 closed days. Unlock: supply added in `ahead` days from t, schedules public by t-1."""
    B = {}
    for p in (RS / "round20/carry/data/borrow").glob("*.parquet"): x = pd.read_parquet(p).lend.sort_index(); x.index = x.index.tz_convert(None); B[bare(p.stem + "USDT")] = x.resample("D").mean()
    B = pd.DataFrame(B).reindex(days); dear = ((B > borrow).rolling(3, min_periods=1).max() > 0).shift(1, fill_value=False)
    f = pd.read_parquet(RS / "round21/vetoes/data/coin_flags.parquet"); f = f[f.kind == f"unlock{ahead}d{int(jump * 100)}"]; U = pd.DataFrame(False, days, sorted(set(f.coin)))
    for c, a, m in zip(f.coin, f.d0, f.n): U.loc[(days > a) & (days <= a + pd.Timedelta(days=int(m))), c] = True
    out = np.zeros((2, n, k), bool)
    for j, c in enumerate(C):
        for i, x in enumerate((dear, U)):
            if bare(c) in x: out[i, :, j] = x[bare(c)].shift(late, fill_value=False).to_numpy()
    return out

def ban(W, bad):
    L = W.clip(0); K = np.where(bad, 0, L); s = K.sum(1, keepdims=True); return K * np.minimum(L.sum(1, keepdims=True) / np.where(s > 0, s, 1), 2) + W.clip(max=0)

def account(W, b=0., cost=1., s0=0, r=None, f=None, can=None, detail=False):
    """one account of held positions; a coin trades to its target when it is over b x cost / 0.15% from it, or must be closed"""
    r = R1 if r is None else r; f = F if f is None else f; can = CAN if can is None else can
    c = COST * cost; gap = b * COST / .0015; h = np.zeros(k); ret, turn = np.zeros(n), np.zeros(n); pnl = np.zeros((n, k)) if detail else None; gross = np.zeros(n)
    for t in range(s0, n - 1):
        w = W[t]; d = np.abs(w - h); go = can[t] & ((d > gap) | ((w == 0) & (h != 0))); dead = ~can[t] & (h != 0)
        new = np.where(go, w, np.where(dead, 0, h)); fee = (np.abs(new - h) * c * go); g = new * r[t] - new * f[t] - fee; ret[t] = g.sum(); turn[t] = np.abs(new - h).sum(); gross[t] = np.abs(new).sum()
        if detail: pnl[t] = g
        h = new * (1 + r[t]) / (1 + ret[t])
    x = pd.Series(ret, days).iloc[s0:n - 1]
    return (x, pd.Series(turn, days).iloc[s0:n - 1], pd.Series(gross, days).iloc[s0:n - 1], pnl) if detail else x

def stat(x):
    e = (1 + x).cumprod(); y = {int(a): round(100 * float((1 + g).prod() - 1), 1) for a, g in x.groupby(x.index.year)}; no = x[x.index.year != max(y, key=y.get)]
    return dict(cagr=round(100 * float(e.iloc[-1] ** (365 / len(x)) - 1), 1), sharpe=round(float(x.mean() / x.std() * 365 ** .5), 2), dd=round(100 * float((1 - e / e.cummax().clip(lower=1)).max()), 1), n=len(x), yr=y,
                nobest=round(100 * float((1 + no).prod() ** (365 / max(len(no), 1)) - 1), 1))

BANDS = (0., .0005, .001, .002, .004)
def roll_band(W, first="2024-04-01", start="2024-07-01", late_info=1, **kw):
    """each 1 January and 1 July the band with the best Sharpe since `first`; the account trades on through the change"""
    s0 = days.get_loc(pd.Timestamp(first)); X = pd.DataFrame({b: account(W, b, s0=s0, **kw) for b in BANDS}); pts = [t for t in pd.date_range(start, days[-2], freq="MS") if t.month in (1, 7)]; out, pick = [], []
    for a, z in zip(pts, pts[1:] + [days[-1]]):
        p = X[X.index < a - pd.Timedelta(days=late_info)]; b = (p.mean() / p.std()).idxmax(); pick.append(b); out.append(X.loc[(X.index >= a) & (X.index < z), b])
    return pd.concat(out), pick, X
