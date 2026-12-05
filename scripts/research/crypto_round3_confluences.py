"""Crypto round 3: which extra conditions help the two long signals? Design data only.

For each condition: the mean 24-hour move (%) when it holds and when it does not, in each half. A condition counts as
helping only when "holds" beats "does not" in BOTH halves. `keep` = the share of events on which it holds.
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
    o, h, lo, c, v, tk = (f[k] for k in ("open", "high", "low", "close", "quote_volume", "taker"))
    fwd = (o.shift(-25) / o.shift(-1) - 1) * 100
    r4 = c.pct_change(4, fill_method=None)
    z4 = (r4 - r4.rolling(168).mean()) / r4.rolling(168).std()  # zscore(roc(close, 4), 168) in the DSL
    tk4 = (tk * v).rolling(4).sum() / v.rolling(4).sum()
    tkz = (tk4 - tk4.rolling(168).mean()) / tk4.rolling(168).std()
    loc = (c - lo) / (h - lo).where(h > lo)
    lo48 = lo.rolling(48).min().shift(1)
    rv = v / v.rolling(20).mean()
    e50, e200 = (c.ewm(span=n, adjust=False).mean() for n in (50, 200))
    atr = pd.DataFrame(np.maximum.reduce([(h - lo).to_numpy(), (h - c.shift(1)).abs().to_numpy(), (lo - c.shift(1)).abs().to_numpy()]),
                       index=c.index, columns=c.columns).ewm(alpha=1 / 14, adjust=False).mean()
    hi168, lo168 = h.rolling(168).max(), lo.rolling(168).min()

    def wide(s: pd.Series) -> pd.DataFrame:
        return pd.DataFrame(np.broadcast_to(s.to_numpy()[:, None], c.shape), index=c.index, columns=c.columns)
    b = c["BTCUSDT"]
    bz4 = wide(z4["BTCUSDT"])
    b24 = wide(b.pct_change(24))
    hour = wide(pd.Series(c.index.hour, index=c.index))
    day = wide(pd.Series(c.index.dayofweek, index=c.index))
    conds = {
        "volume > 1.5x its 20-bar average": rv > 1.5, "volume > 3x its 20-bar average": rv > 3,
        "RSI14 < 30": q.rsi(c, 14) < 30, "RSI14 < 40": q.rsi(c, 14) < 40,
        "taker z > 1": tkz > 1, "taker z > 1.5": tkz > 1.5, "this bar's taker share > 52%": tk > 0.52,
        "close in the top 25% of its bar": loc > 0.75, "lower wick over half the bar": (pd.DataFrame(np.minimum(o, c), index=c.index, columns=c.columns) - lo) > 0.5 * (h - lo),
        "coin 4h move z < -1.5": z4 < -1.5, "coin 4h move z < -3": z4 < -3,
        "BTC 4h move z < -1": bz4 < -1, "BTC 4h move z < -2": bz4 < -2, "BTC 24h above -3%": b24 > -0.03,
        "BTC above its 200-day average": wide(b > b.rolling(4800).mean()), "BTC above its 200-hour EMA": wide(b > b.ewm(span=200, adjust=False).mean()),
        "coin above EMA200": c > e200, "coin below EMA50 by 2+ ATR": c < e50 - 2 * atr,
        "bottom third of its 7-day range": (c - lo168) / (hi168 - lo168) < 0.33, "ATR above 1.5% of price": atr / c > 0.015,
        "London or New York hours (07-21 UTC)": (hour >= 7) & (hour < 21), "weekend": day >= 5,
    }
    sigs = {"SWEEP: 48h low swept, close back above, close_loc > 0.6, taker z > 0.5": (lo < lo48) & (c > lo48) & (loc > 0.6) & (tkz > 0.5),
            "FLUSH: coin and BTC 4h move z < -2": (z4 < -2) & (bz4 < -2)}
    for name, s in sigs.items():
        s = s.fillna(False).astype(bool) & ok
        s &= ~s.shift(1, fill_value=False)
        e = fwd.where(s).stack().dropna()
        early = e.index.get_level_values(0) < q.SPLIT
        print(f"{name}\n  all: {len(e)} events, {e[early].mean():+.2f} to 2022, {e[~early].mean():+.2f} in 2023-24")
        for cn, cond in conds.items():
            on = cond.fillna(False).astype(bool).where(s).stack().reindex(e.index).fillna(False).astype(bool).to_numpy()
            if on.mean() < 0.05 or on.mean() > 0.97:
                continue
            a1, a0, b1, b0 = (e[m].mean() for m in (early & on, early & ~on, ~early & on, ~early & ~on))
            good = a1 > a0 and b1 > b0
            print(f"  {'+' if good else ' '} {cn:38s} keep {on.mean():4.0%}  to22 {a1:+5.2f} vs {a0:+5.2f}   23-24 {b1:+5.2f} vs {b0:+5.2f}")


if __name__ == "__main__":
    main()
