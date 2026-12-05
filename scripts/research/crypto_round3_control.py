"""Crypto round 3: are the three long signals better than buying the same coins in the same conditions? Design data only.

Control: every bar of the same coin in the same calendar month that passes the signal's market filter (BTC above its
200-day average, or no filter). Excess = the signal's 24-hour move minus the mean control move of its coin and month.
Also: the number of distinct days with a signal, and the share of signals on the busiest 5% of those days.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_round3_ideas as q


def main() -> None:
    f, ok = q.panel()
    o, c, lo, h, v, tk = (f[k] for k in ("open", "close", "low", "high", "quote_volume", "taker"))
    fwd = (o.shift(-25) / o.shift(-1) - 1) * 100
    btc = c["BTCUSDT"]
    up = (btc > btc.rolling(4800).mean()).to_numpy()[:, None] & np.ones(c.shape, bool)
    sd = c.pct_change(fill_method=None).rolling(168).std()
    z4 = c.pct_change(4, fill_method=None) / (sd * 2)
    part = (z4 < -2).sum(axis=1) / z4.notna().sum(axis=1)
    flush = np.broadcast_to((part > 0.4).to_numpy()[:, None], c.shape)
    ema200 = c.ewm(span=200, adjust=False).mean()
    lo48 = lo.rolling(48).min().shift(1)
    loc = (c - lo) / (h - lo).where(h > lo)
    tk4 = (tk * v).rolling(4).sum() / v.rolling(4).sum()
    tkz = (tk4 - tk4.rolling(168).mean()) / tk4.rolling(168).std()
    rsi2 = q.rsi(c, 2)
    btc_z = (btc.pct_change(4) / (btc.pct_change().rolling(168).std() * 2)).to_numpy()[:, None]
    btc_drop = np.broadcast_to(btc_z < -2, c.shape)
    swept = (lo < lo48) & (c > lo48)
    none = np.ones(c.shape, bool)
    sigs = {
        "1  flush (40% of coins down 2 sd)": ((z4 < -2) & flush, none),
        "1b flush, BTC down 2 sd instead of breadth": ((z4 < -2) & btc_drop, none),
        "1c flush + close in the top 40% of its bar": ((z4 < -2) & flush & (loc > 0.6), none),
        "9  sweep reclaim + taker buying": (swept & (loc > 0.6) & (tkz > 0.5), none),
        "9b sweep reclaim, no taker filter": (swept & (loc > 0.6), none),
        "9c sweep reclaim + 2x volume, no taker": (swept & (loc > 0.6) & (v > 2 * v.rolling(168).mean()), none),
        "9d sweep reclaim + taker buying, BTC uptrend": (swept & (loc > 0.6) & (tkz > 0.5) & up, up),
        "10 RSI2<5, above EMA200, BTC uptrend": ((rsi2 < 5) & (c > ema200) & up, up),
        "10b RSI2<5, above EMA200, any BTC": ((rsi2 < 5) & (c > ema200), none),
        "10c RSI2<5, BTC uptrend, any EMA200": ((rsi2 < 5) & up, up),
    }
    month = pd.Index(c.index.strftime("%Y-%m"))
    print(f"{'signal':46s} {'events':>6s} {'days':>5s} {'top5%':>5s} {'move':>6s} {'control':>7s} {'excess':>6s} {'to22':>6s} {'23-24':>6s} t(day)")
    for name, (s, cond) in sigs.items():
        s = s.fillna(False).astype(bool) & ok
        s &= ~s.shift(1, fill_value=False)
        base = fwd.where(ok & cond).groupby(month).transform("mean")
        ex = (fwd - base).where(s).stack().dropna()
        raw, ctl = fwd.where(s).stack().dropna(), base.where(s).stack().dropna()
        t = ex.index.get_level_values(0)
        day = t.floor("D")
        n = pd.Series(1, index=day).groupby(level=0).sum().sort_values(ascending=False)
        m = ex.groupby(day).mean()
        print(f"{name:46s} {len(ex):6d} {len(n):5d} {n.head(max(1, len(n) // 20)).sum() / n.sum():5.0%} {raw.mean():+6.2f} {ctl.mean():+7.2f} "
              f"{ex.mean():+6.2f} {ex[t < q.SPLIT].mean():+6.2f} {ex[t >= q.SPLIT].mean():+6.2f} {m.mean() / (m.std() / np.sqrt(len(m))):+5.1f}", flush=True)


if __name__ == "__main__":
    main()
