"""Replay every crypto paper plan (filled and unfilled) on 1m bars with other sides, entries, exits, fees. Net R per plan."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent
MAJ = {"BTCUSDT", "ETHUSDT"}

def load():
    a = pd.concat([pd.read_csv(H / f"data/{k}.csv").assign(src=k) for k in ("trades", "unfilled")], ignore_index=True)
    a = a[(a.mkt == "crypto") & a.stop0.notna() & a.entry.notna()].copy()
    a["t0"] = a.created.fillna(a.opened); a["s"] = np.where(a.side == "long", 1, -1)
    a["grp"] = np.select([a.spec.eq("limit:intraday"), a.spec.eq("limit:swing"), a.spec.fillna("").str.contains("sweep")], ["lim_intra", "lim_swing", "ict"], "other")
    return a

_c = {}
def bars(sym):
    if sym not in _c:
        f = H / f"data/m1/{sym.replace(':', '-')}.parquet"
        _c[sym] = pd.read_parquet(f).sort_values("t").to_numpy() if f.exists() else None
    return _c[sym]

def one(p, entry="limit", rev=False, tp=2.0, sl=1.0, tmax=None, maker=False, through=0.0, exact=False, side=None):
    """Net R (R = the plan's own entry-to-stop distance) or nan when not filled. Stop first when a bar holds both."""
    B = bars(p.sym)
    if B is None: return np.nan
    hor = (72 if p.kind == "intraday" else 240) * 3600
    i0 = np.searchsorted(B[:, 0], p.t0 // 60 * 60 + 60)      # first full minute after the plan
    i1 = np.searchsorted(B[:, 0], p.t0 + hor)
    b = B[i0:i1]
    if len(b) < 5: return np.nan
    s, px, d = p.s, p.entry, abs(p.entry - p.stop0)
    slip = (2 if p.sym.split(":")[1].split("USDT")[0] in ("BTC", "ETH") else 10) / 1e4
    fee_in = fee_out = 5e-4
    if entry == "limit" and p.type == "limit":
        lim_exp = p.expires if p.expires == p.expires else p.t0 + 36000
        hit = np.flatnonzero((b[:, 3] <= px * (1 - through)) if s > 0 else (b[:, 2] >= px * (1 + through)))
        gone = np.flatnonzero((b[:, 2] >= p.target) if s > 0 else (b[:, 3] <= p.target)) if p.target == p.target else np.array([], int)
        if not len(hit) or b[hit[0], 0] > lim_exp or (len(gone) and gone[0] < hit[0]): return np.nan
        k = hit[0]; e = px; e_slip = slip if rev else 0
        if maker and not rev: fee_in = 2e-4
    else:
        k = 0; e = b[0, 1]; e_slip = slip
        if d <= 0: return np.nan
    q = side if side is not None else (-s if rev else s)
    w = b[k:]
    if tmax: w = w[w[:, 0] <= w[0, 0] + tmax * 3600]
    if exact:   # the true mirror: old stop is the new target, old target the new stop
        up_stop, tgt = e - q * abs(p.target - px) if p.target == p.target else e - q * 2 * d, e + q * d
    else: up_stop, tgt = e - q * sl * d, (e + q * tp * d if tp else np.inf * q)
    st = np.flatnonzero((w[:, 3] <= up_stop) if q > 0 else (w[:, 2] >= up_stop)); st = st[0] if len(st) else 10**9
    tg = np.flatnonzero((w[1:, 2] >= tgt) if q > 0 else (w[1:, 3] <= tgt)); tg = tg[0] + 1 if len(tg) else 10**9
    if st == tg == 10**9: x, xs = w[-1, 4], slip
    elif st <= tg: x, xs = up_stop, slip; x = min(x, w[st, 1]) if (q > 0 and st > 0) else max(x, w[st, 1]) if st > 0 else x
    else: x, xs = tgt, 0; fee_out = 2e-4 if maker else 5e-4
    e2, x2 = e * (1 + q * e_slip), x * (1 - q * xs)
    return (q * (x2 - e2) - fee_in * e2 - fee_out * x2) / d

def run(a, **k): return pd.Series([one(p, **k) for p in a.itertuples()], a.index)

def summ(r, a):
    x = r.dropna(); 
    if len(x) < 5: return dict(n=len(x))
    dd = x.groupby(pd.to_datetime(a.t0[x.index], unit="s").dt.floor("4h")).agg(["sum", "size"])   # clustered by 4h block
    m = x.mean(); se = np.sqrt(((dd["sum"] - m * dd["size"]) ** 2).sum()) / len(x)
    return dict(n=len(x), R=round(m, 3), t=round(m / se, 2), win=round((x > 0).mean(), 2), tot=round(x.sum(), 1))
