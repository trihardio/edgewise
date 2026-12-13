"""Round 14 shared regime labels: one definition for every workstream (written by the lead, 2026-12-11).

Label of session t uses closes up to and including t only, so it may gate a decision taken at the close of t
(fill at t+1's open or later). Never use the label of t to trade inside bar t.

    bull  : close > SMA200 and SMA50 > SMA200
    bear  : close < SMA200 and SMA50 < SMA200
    mixed : anything else (and the first 200 bars, which read NaN -> "none")

Episodes: maximal runs of "bear" (resp. "bull"), gaps of other labels of at most GAP bars bridged, kept when at least
MIN_LEN bars long. Markets: IDX = IDX:COMPOSITE (Yahoo ^JKSE, sessions); crypto = BINANCE:BTCUSDT daily (calendar days).
IDX breadth (share of stocks above their 50-day average, `data/cache/breadth_idx.csv`) is attached for reference; it
uses today's listing, so old values lean slightly high.

Run: .venv/bin/python scripts/research/round14/regimes.py  -> writes regimes_<market>.csv and episodes.csv beside it.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
GAP = 10
MIN_LEN = 40
SOURCES = {"idx": ("IDX:COMPOSITE", "2000-01-01"), "crypto": ("BINANCE:BTCUSDT", "2017-08-01")}


def label(close: pd.Series) -> pd.DataFrame:
    s50, s200 = close.rolling(50).mean(), close.rolling(200).mean()
    lab = pd.Series("mixed", index=close.index)
    lab[(close > s200) & (s50 > s200)] = "bull"
    lab[(close < s200) & (s50 < s200)] = "bear"
    lab[s200.isna()] = "none"
    return pd.DataFrame({"close": close, "sma50": s50, "sma200": s200, "regime": lab})


def episodes(lab: pd.Series, which: str) -> list[tuple[pd.Timestamp, pd.Timestamp, int]]:
    """Runs of `which`, bridging gaps of at most GAP bars, at least MIN_LEN bars long: (first, last, bars)."""
    idx = [i for i, v in enumerate(lab.to_numpy()) if v == which]
    out, start, prev = [], None, None
    for i in idx:
        if start is None:
            start = prev = i
        elif i - prev - 1 <= GAP:
            prev = i
        else:
            out.append((start, prev))
            start = prev = i
    if start is not None:
        out.append((start, prev))
    return [(lab.index[a], lab.index[b], b - a + 1) for a, b in out if b - a + 1 >= MIN_LEN]


def build() -> pd.DataFrame:
    from edgewise.data.market import load_ohlcv

    rows = []
    for market, (sym, start) in SOURCES.items():
        bars = load_ohlcv(sym, "1d", start=start)
        df = label(bars["close"].astype(float))
        if market == "idx":
            from edgewise.data import breadth as br

            df["breadth50"] = br.for_bars(bars, 50, "idx")
        df.to_csv(HERE / f"regimes_{market}.csv")
        for which in ("bear", "bull"):
            for a, b, n in episodes(df["regime"], which):
                seg = df.loc[a:b, "close"]
                rows.append({"market": market, "regime": which, "first": a.date(), "last": b.date(), "bars": n,
                             "change_pct": round((seg.iloc[-1] / seg.iloc[0] - 1) * 100, 1)})
    ep = pd.DataFrame(rows)
    ep.to_csv(HERE / "episodes.csv", index=False)
    return ep


def _selfcheck() -> None:
    idx = pd.date_range("2020-01-01", periods=12, freq="D")
    lab = pd.Series(["bear"] * 3 + ["mixed"] * 2 + ["bear"] * 3 + ["bull"] * 4, index=idx)
    global MIN_LEN, GAP
    keep = MIN_LEN, GAP
    MIN_LEN, GAP = 2, 2
    try:
        assert episodes(lab, "bear") == [(idx[0], idx[7], 8)], episodes(lab, "bear")  # the 2-bar gap is bridged
        assert episodes(lab, "bull") == [(idx[8], idx[11], 4)]
    finally:
        MIN_LEN, GAP = keep
    c = pd.Series(range(1, 301), dtype=float)
    assert label(c)["regime"].iloc[-1] == "bull" and label(c[::-1].reset_index(drop=True))["regime"].iloc[-1] == "bear"


if __name__ == "__main__":
    _selfcheck()
    ep = build()
    for m in ("idx", "crypto"):
        print(m)
        print(ep[(ep.market == m) & (ep.regime == "bear")].to_string(index=False))
