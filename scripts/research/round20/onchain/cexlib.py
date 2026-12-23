"""Coins held by exchanges (DefiLlama wallets): clean daily flows and balances per coin, prices, perp returns with funding, and a slow long-short book. A value dated d is read at 00:00 UTC of d and used from 00:00 of d+1 (lag 1)."""
import glob, os, numpy as np, pandas as pd, pyarrow.parquet as pq
from lib import D
from coins import spot, rets, perp, T
MAP = {"WETH": "ETH", "WBTC": "BTC", "TRON": "TRX", "WBNB": "BNB", "STETH": None, "USDT0": "USDT", "WAVAX": "AVAX", "WSOL": "SOL"}
BAD = {"USDT", "USDC", "BUSD", "TUSD", "FDUSD", "DAI", "USDP", "USD1", "RLUSD", "PYUSD", "USDE", "PAXG", "XAUT", "EUR", "WBETH", "BETH", "UST", "USTC", "BTC"}; IDX = pd.date_range("2022-11-15", "2026-12-22")


def load(only=None):
    """{exchange: (quantity, dollars)} for coins that ever held over $1M there."""
    out = {}
    for p in sorted(glob.glob(str(D / "cex/*.parquet"))):
        s = os.path.basename(p)[:-8]
        if only and s not in only: continue
        d = pd.read_parquet(p); d["sym"] = d.sym.astype(str).str.upper().map(lambda x: MAP.get(x, x)); d = d[d.sym.notna()]; d["day"] = d.day.dt.normalize(); k = d.groupby("sym").usd.max(); d = d[d.sym.isin(k[k > 1e6].index)]
        g = d.groupby(["day", "sym"])[["qty", "usd"]].sum(); q, v = (g[c].unstack().astype("float64").reindex(IDX).ffill(limit=3) for c in ("qty", "usd")); out[s] = q, v
    return out


def universe(X):
    have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); return [s + "USDT" for s in sorted({c for q, _ in X.values() for c in q}) if s + "USDT" in have and s not in BAD]


def clean(X, U, jump=.25, floor=3e5):
    """Net coins in per day over all exchanges and the balance they are measured on. A day's change above `jump` of a balance is a wallet added or moved, so it counts as no flow."""
    fl, ba = (pd.DataFrame(0., IDX, U) for _ in range(2))
    for q, v in X.values():
        a = [x for x in q if x + "USDT" in U]; x = q[a].set_axis([z + "USDT" for z in a], axis=1); big = (v[a].set_axis(x.columns, axis=1) > floor); g = x.pct_change(fill_method=None).abs(); dx = x.diff().where((g < jump) & big, 0).fillna(0); fl[x.columns] += dx; ba[x.columns] += x.where(big).fillna(0)
    return fl, ba


class Px:
    def __init__(s, U):
        o, c, q = (x.reindex(IDX) for x in spot(U)); s.c, s.r = c, rets(o, c); s.liq = q.rolling(30, min_periods=20).median().shift(1); s.live = (s.liq > 1e6) & s.r.notna() & (c.rolling(60).count().shift(1) >= 55); pr, fu = perp(U); s.pr, s.fu = pr.reindex(index=IDX, columns=U), fu.reindex(index=IDX, columns=U).fillna(0)


def book(s, P, hold=21, frac=1 / 3, lag=1, cost=.0020, u=None, short="spot", wgt=False):
    """s: score, high = buy. Overlapping sleeves of `hold` days. Returns (long leg, short leg, weights)."""
    s = s.replace([np.inf, -np.inf], np.nan).shift(lag).where(P.live if u is None else u); k = s.rank(axis=1, pct=True); n = s.notna().sum(axis=1); hi, lo = (k > 1 - frac) * 1., (k <= frac) * 1.
    if short == "perp": lo = lo.where(P.pr.notna(), 0)
    w = hi.div(hi.sum(axis=1), axis=0).fillna(0); v = lo.div(lo.sum(axis=1), axis=0).fillna(0); w[n < 15] = 0; v[n < 15] = 0; w, v = w.rolling(hold).mean().fillna(0), v.rolling(hold).mean().fillna(0); y = P.r if short == "spot" else (P.pr - P.fu)
    return (w * P.r.fillna(0)).sum(axis=1) - cost * w.diff().abs().sum(axis=1), -(v * y.fillna(0)).sum(axis=1) - (cost if short == "spot" else .0015) * v.diff().abs().sum(axis=1), (w - v) / 2
