"""Self-checks before any design number is read (assert-based):
1. a hand-computed SHORT through the real engine on synthetic daily bars: entry at the next open with 10 bps slippage,
   0.05% fee a side, stop hit intrabar; engine R against the hand R; real funding in R (short receives a positive rate)
   against a hand sum; the 2x-cost twin.
2. the funding guard: 24 h window (close - 24 h, close], paid by shorts only.
3. the paired statistics: kept-minus-dropped difference and its day-clustered t against a hand computation; the
   per-listing paired t.

  .venv/bin/python -I scripts/research/crypto_round11/listing_structure/selftest.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402  (round 10 loaders, design cut)
import stats  # noqa: E402

from edgewise.backtest import batch  # noqa: E402
from edgewise.strategies.spec import load_spec  # noqa: E402

NAME = "BINANCE:SYNTHUSDT.P"


def frame(rows):
    idx = pd.date_range("2021-01-01", periods=len(rows), freq="1D", tz="UTC")
    df = pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx)
    df["volume"] = 1.0
    df.attrs["symbol"] = NAME
    return df


def sig_for(df, short, sd):
    n = len(df)
    s = df.copy()
    s["long_entry"] = False
    s["short_entry"] = np.isin(np.arange(n), short)
    s["long_score"] = s["short_score"] = 0.0
    s["exit_long"] = s["exit_short"] = False
    s["early_long"] = s["early_short"] = False
    s["stop_dist"] = s["stop_dist_short"] = sd
    return s


def test_short_stop_and_funding():
    run._init()
    rows = [(100, 101, 99, 100), (100, 101, 97, 98),   # bar 1: signal (close 98)
            (98, 99, 96, 97), (97, 104, 96, 103),      # bar 2: entry at the open 98; bar 3 high 104 > stop
            (103, 104, 102, 103)]
    df = frame(rows)
    spec = load_spec(str(run.write_specs.cache["V08-main"]))   # no target, no partial: a clean stop
    s = batch.stock_spec(spec, "swing", NAME, 126, None, 105)
    sig = sig_for(df, [1], 5.0)
    c = run.r10.costs(NAME)
    t = run.run_engine(s, df, NAME, sig, c)
    assert len(t) == 1 and t.iloc[0]["reason"] in ("stop", "stop_gap"), t
    e = 98 * (1 - 0.001)                  # short fills 10 bps below the open
    stop = e + 5.0
    f = stop * (1 + 0.001)                # buy-back 10 bps above the stop
    want = ((e - f) - e * 0.0005 - f * 0.0005) / 5.0
    got = float(t.iloc[0]["r"])
    assert abs(got - want) < 1e-6, (got, want)
    t2 = run.run_engine(s, df, NAME, sig, c.scaled(2.0))
    e2, f2 = 98 * (1 - 0.002), (98 * (1 - 0.002) + 5.0) * (1 + 0.002)
    want2 = ((e2 - f2) - e2 * 0.001 - f2 * 0.001) / 5.0
    assert abs(float(t2.iloc[0]["r"]) - want2) < 1e-6, (float(t2.iloc[0]["r"]), want2)
    # funding: +0.05% every 8 h from day 0; the short is open from day 2 00:00 to day 3 00:00 (stop on bar 3, exit_time
    # = bar 3's index): settlements in (day2 00:00, day3 00:00] = 08:00, 16:00, 00:00 = 3 x 0.05% received on entry
    st = pd.date_range("2021-01-01", periods=15, freq="8h", tz="UTC")
    run.r10._FUND["SYNTHUSDT"] = pd.Series(0.0005, index=st)
    fr = run.r10.funding_r(t, "SYNTHUSDT", df, [])[0]
    want_f = 3 * 0.0005 * e / 5.0
    assert abs(fr - want_f) < 1e-9, (fr, want_f)
    return round(got, 6), round(want, 6), round(fr, 6)


def test_guard():
    idx = pd.date_range("2021-01-01", periods=4, freq="1D", tz="UTC")
    st = pd.date_range("2021-01-01", periods=12, freq="8h", tz="UTC")
    rate = pd.Series(-0.0001, index=st)
    rate.iloc[4:7] = -0.001               # day 1 08:00, 16:00 and day 2 00:00: -0.3% in 24 h
    run.r10._FUND["SYNTHGUARD"] = rate
    g = run.guard_mask("SYNTHGUARD", idx)
    # bar 1 (day 1) closes at day 2 00:00: window (day1 00:00, day2 00:00] = -0.1 -0.1 -0.1 % -> paid 0.3% >= 0.274%
    assert g.tolist() == [False, True, False, False], g
    run.r10._FUND["SYNTHGUARD"] = -rate   # shorts receive: never guarded
    assert not run.guard_mask("SYNTHGUARD", idx).any()


def test_paired():
    day = pd.to_datetime(["2021-01-01", "2021-01-01", "2021-01-02", "2021-01-03", "2021-01-04", "2021-01-05"], utc=True)
    R = np.array([1.0, 0.0, 2.0, -1.0, 0.5, -0.5])
    keep = np.array([True, False, True, False, True, False])
    d, t = stats.kept_vs_dropped(R, keep, day)
    assert abs(d - (np.mean([1, 2, 0.5]) - np.mean([0, -1, -0.5]))) < 1e-12
    # hand CR1: X = [1, keep]; clusters = days; small-sample factor G/(G-1) * (N-1)/(N-K)
    X = np.column_stack([np.ones(6), keep.astype(float)])
    b = np.linalg.solve(X.T @ X, X.T @ R)
    u = R - X @ b
    bread = np.linalg.inv(X.T @ X)
    meat = np.zeros((2, 2))
    for g in np.unique(day):
        k = day == g
        s = X[k].T @ u[k]
        meat += np.outer(s, s)
    G, N = 5, 6
    V = bread @ meat @ bread * G / (G - 1) * (N - 1) / (N - 2)
    assert abs(t - b[1] / np.sqrt(V[1, 1])) < 1e-12
    a = pd.DataFrame({"symbol": ["A", "A", "B", "C"], "R": [1.0, 0.5, -1.0, 2.0]})
    p = pd.DataFrame({"symbol": ["A", "B", "C", "D"], "R": [0.5, -0.5, 1.0, 0.2]})
    m, tt, n = stats.per_listing(a, p)
    diffs = np.array([1.0, -0.5, 1.0, -0.2])   # A 1.5-0.5, B -1+0.5, C 2-1, D 0-0.2
    assert n == 4 and abs(m - diffs.mean()) < 1e-12
    assert abs(tt - diffs.mean() / (diffs.std(ddof=1) / 2)) < 1e-12


if __name__ == "__main__":
    print("short stop R (engine, hand), funding R:", test_short_stop_and_funding())
    test_guard()
    test_paired()
    print("selftest ok")
