"""Crypto round 3, step 1 for new intraday ideas: does price move after the signal, by more than the cost?

Protocol: vault/30-Research/2026-11-29 Crypto strategies round 3, managed exits.md. DESIGN DATA ONLY (entries before
2025-01-01). Point-in-time top-100 perps, delisted included. A signal uses closed bars up to t; the move is measured
from the next bar's open. No stops or targets here: this asks whether the entry has any edge for exits to manage.

Reported per idea: events, events a year, mean gross move in % (signed for the side) after 4, 12, 24 and 48 hours, the
24-hour mean in each half (to 2022, 2023-24), and a t-stat on daily means (events on one day are one observation, since
coins move together). Round-trip cost to beat: 0.30% on alts (2 x 0.05% fee + 2 x 10 bps slippage), before funding.

  .venv/bin/python -I scripts/research/crypto_round3_ideas.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crypto_perp_data as perp

END = pd.Timestamp("2025-01-01", tz="UTC")
SPLIT = pd.Timestamp("2023-01-01", tz="UTC")
HOURS = (4, 12, 24, 48)
COINS = 160


def panel() -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    mem = {m: v for m, v in perp.members().items() if m < f"{END:%Y-%m}"}
    months: dict[str, int] = {}
    for v in mem.values():
        for c in v:
            months[c] = months.get(c, 0) + 1
    coins = sorted(months, key=lambda c: (-months[c], c))[:COINS]
    got = {c: d[d.index < END] for c in coins if (d := perp.load(c, "1h")) is not None}
    idx = pd.date_range(min(d.index[0] for d in got.values()), END, freq="1h", inclusive="left")
    f = {k: pd.DataFrame({c: d[k] for c, d in got.items()}, dtype="float32").reindex(idx)
         for k in ("open", "high", "low", "close", "quote_volume", "taker")}
    key = pd.Index(idx.strftime("%Y-%m"))
    ok = pd.DataFrame({c: key.isin([m for m, v in mem.items() if c in v]) for c in got}, index=idx)
    return f, ok


def rsi(c: pd.DataFrame, n: int) -> pd.DataFrame:
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.where(dn > 0))


def ideas(f: dict[str, pd.DataFrame]) -> dict[str, tuple[int, pd.DataFrame]]:
    o, h, lo, c, v, tk = (f[k] for k in ("open", "high", "low", "close", "quote_volume", "taker"))
    r1, r4, r24 = c.pct_change(fill_method=None), c.pct_change(4, fill_method=None), c.pct_change(24, fill_method=None)
    btc = c["BTCUSDT"]
    b24, trend = btc.pct_change(24), btc > btc.rolling(200 * 24).mean()
    sd = r1.rolling(168).std()
    z4 = r4 / (sd * 2)
    res4 = r4.sub(r4["BTCUSDT"], axis=0)
    rz4 = res4 / (res4.rolling(168).std())
    rv = v / v.rolling(168).mean()
    tk4 = (tk * v).rolling(4).sum() / v.rolling(4).sum()
    tkz = (tk4 - tk4.rolling(168).mean()) / tk4.rolling(168).std()
    loc = (c - lo) / (h - lo).where(h > lo)
    ema200, ema20 = c.ewm(span=200, adjust=False).mean(), c.ewm(span=20, adjust=False).mean()
    hi48, lo48 = h.rolling(48).max().shift(1), lo.rolling(48).min().shift(1)
    breadth = (z4 < -2).sum(axis=1) / z4.notna().sum(axis=1)
    rank = r24.rank(axis=1, pct=True)
    bw = c.rolling(48).std() / c.rolling(48).mean()
    tight = bw < bw.rolling(336).quantile(0.2)
    hour = pd.Series(c.index.hour, index=c.index)

    def when(s: pd.Series) -> pd.DataFrame:  # a market-wide condition, for every coin
        return pd.DataFrame(np.broadcast_to(s.to_numpy()[:, None], c.shape), index=c.index, columns=c.columns)

    return {
        "1 market flush: 40% of coins down 2 sd in 4h, buy": (1, (z4 < -2) & when(breadth > 0.4)),
        "2 coin-only drop vs BTC (4 sd, 2x volume), buy": (1, (rz4 < -4) & (rv > 2) & when(b24 > -0.03)),
        "2s coin-only spike vs BTC (4 sd, 2x volume), short": (-1, (rz4 > 4) & (rv > 2) & when(b24 < 0.03)),
        "3 heavy taker selling absorbed (close high), buy": (1, (tkz < -2) & (loc > 0.7) & (rv > 1.5)),
        "3s heavy taker buying absorbed (close low), short": (-1, (tkz > 2) & (loc < 0.3) & (rv > 1.5)),
        "4 uptrend dip + taker buying returns, buy": (1, (c > ema200) & (c.shift(1) < ema20) & (c > ema20) & (tkz > 1)),
        "4s downtrend bounce + taker selling returns, short": (-1, (c < ema200) & (c.shift(1) > ema20) & (c < ema20) & (tkz < -1)),
        "5 48h high break + taker buying + BTC uptrend, buy": (1, (c > hi48) & (c.shift(1) <= hi48) & (tkz > 1.5) & (rv > 2) & when(trend)),
        "5s 48h low break + taker selling + BTC downtrend, short": (-1, (c < lo48) & (c.shift(1) >= lo48) & (tkz < -1.5) & (rv > 2) & when(~trend)),
        "6 top 5% 24h gainers at 00:00 UTC, buy": (1, (rank > 0.95) & when(hour == 23)),
        "6s top 5% 24h gainers at 00:00 UTC, short": (-1, (rank > 0.95) & when(hour == 23)),
        "7 bottom 5% 24h losers at 00:00 UTC, buy": (1, (rank < 0.05) & when(hour == 23)),
        "8 squeeze, then break up + taker buying, buy": (1, tight.shift(1, fill_value=False) & (c > hi48) & (tkz > 1)),
        "8s squeeze, then break down + taker selling, short": (-1, tight.shift(1, fill_value=False) & (c < lo48) & (tkz < -1)),
        "9 48h low swept and reclaimed + taker buying, buy": (1, (lo < lo48) & (c > lo48) & (loc > 0.6) & (tkz > 0.5)),
        "9s 48h high swept and lost + taker selling, short": (-1, (h > hi48) & (c < hi48) & (loc < 0.4) & (tkz < -0.5)),
        "10 RSI2 under 5 in an uptrend (BTC up), buy": (1, (rsi(c, 2) < 5) & (c > ema200) & when(trend)),
        "11 parabolic 24h (+30%) with taker buying fading, short": (-1, (r24 > 0.30) & (tkz < -1) & (c < o)),
        "12 US open (13:00 UTC), 24h leaders in BTC uptrend, buy": (1, (rank > 0.8) & when(hour == 12) & when(trend)),
    }


def main() -> None:
    f, ok = panel()
    o = f["open"]
    fwd = {k: (o.shift(-1 - k) / o.shift(-1) - 1) * 100 for k in HOURS}
    years = ok.any(axis=1).sum() / 8766
    print(f"{o.shape[1]} coins, {years:.1f} years of design data; mean gross move % (cost to beat 0.30% on alts)")
    print(f"{'idea':58s} {'events':>7s} {'a year':>7s} " + " ".join(f"{k:>3d}h  " for k in HOURS) + " 24h to22  23-24   t(day)")
    for name, (side, sig) in ideas(f).items():
        s = sig.fillna(False).astype(bool) & ok
        s &= ~s.shift(1, fill_value=False)  # the first bar of a run: one event, not one per hour
        x = {k: (fwd[k].where(s) * side).stack().dropna() for k in HOURS}
        e = x[24]
        t = e.index.get_level_values(0)
        day = e.groupby(t.floor("D")).mean()
        tstat = day.mean() / (day.std() / np.sqrt(len(day))) if len(day) > 20 else np.nan
        print(f"{name:58s} {len(e):7d} {len(e) / years:7.0f} " + " ".join(f"{x[k].mean():+5.2f} " for k in HOURS)
              + f" {e[t < SPLIT].mean():+6.2f} {e[t >= SPLIT].mean():+6.2f} {tstat:+6.1f}", flush=True)


if __name__ == "__main__":
    main()
