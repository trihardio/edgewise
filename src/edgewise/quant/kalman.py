"""Kalman filter on a noisy price: local linear trend (level + trend), tuned by maximum likelihood.

The observation is log price in basis points from the series' first price: y = 1e4 * ln(p / p0). State x = (level, trend),
one time step = one bar (1 s bar for Binance spot, otherwise the shortest bar the source has).

    x[t] = F x[t-1] + w,  w ~ N(0, q * Qs)   F = [[1, 1], [0, 1]]   Qs = [[1/3, 1/2], [1/2, 1]]  (white-noise acceleration)
    y[t] = level[t] + v,  v ~ N(0, r)

One number q sets how fast level and trend may move, one number r how noisy a tick is: the two sliders on the page.
The first two observations start the filter (level = y1, trend = y1 - y0, P = r * [[1, 1], [1, 2]]); their rows carry no
innovation (NaN). Everything in this file is mirrored line for line by ui/src/quant/lab/kalmanmath.ts and the two are
checked against each other on a fixture (tests/test_kalman.py writes it, ui/tests/kalmanmath.test.ts reads it).

Nothing here looks ahead: row t uses y[0..t] only. The auto-tune reads only the history window it is given.
Maths and a measured comparison with an EMA: vault note "2026-12-05 Kalman filter vs EMA, measured".
"""

from __future__ import annotations

import itertools
import logging
import math
import time
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError

log = logging.getLogger(__name__)

QS = np.array([[1 / 3, 1 / 2], [1 / 2, 1.0]])
F = np.array([[1.0, 1.0], [0.0, 1.0]])
H = np.array([[1.0, 0.0]])
HIST = 300  # observations the auto-tune reads, and the history shown
REPLAY = 120  # observations replayed as ticks when the market is closed
HORIZON = 16  # forecast steps


def _nans(n: int) -> np.ndarray:
    return np.full(n, np.nan)


def run(y: np.ndarray, q: float, r: float) -> dict[str, Any]:
    """Filter `y` (n >= 3). Arrays have one entry per observation; the per-step ones are NaN for the first two rows.

    level, trend, p00, p01, p11: the state after the update (P is its covariance).
    pred, pred_var: the level predicted from the row before, and its variance P[0,0] before the update.
    s: innovation variance (pred_var + r); v: innovation (y - pred); k0, k1: Kalman gain; loglik: sum over rows 2.. .
    """
    y = np.asarray(y, dtype=float)
    n = len(y)
    if n < 3:
        raise ValueError("need at least 3 observations")
    out = {k: _nans(n) for k in ("level", "trend", "p00", "p01", "p11", "pred", "pred_var", "s", "v", "k0", "k1")}
    out["level"][0], out["trend"][0], out["p00"][0], out["p01"][0], out["p11"][0] = y[0], 0.0, r, 0.0, 0.0
    x0, x1 = y[1], y[1] - y[0]
    p00, p01, p11 = r, r, 2 * r
    out["level"][1], out["trend"][1], out["p00"][1], out["p01"][1], out["p11"][1] = x0, x1, p00, p01, p11
    ll = 0.0
    for t in range(2, n):
        # predict: project the state forward one step, add the process noise
        a0 = x0 + x1
        a1 = x1
        b00 = p00 + 2 * p01 + p11 + q / 3
        b01 = p01 + p11 + q / 2
        b11 = p11 + q
        # update: fold in y[t], weighted by the gain
        s = b00 + r
        k0, k1 = b00 / s, b01 / s
        v = y[t] - a0
        x0, x1 = a0 + k0 * v, a1 + k1 * v
        p00, p01, p11 = b00 - k0 * b00, b01 - k0 * b01, b11 - k1 * b01
        ll += -0.5 * (math.log(2 * math.pi * s) + v * v / s)
        for k, val in (("level", x0), ("trend", x1), ("p00", p00), ("p01", p01), ("p11", p11), ("pred", a0),
                       ("pred_var", b00), ("s", s), ("v", v), ("k0", k0), ("k1", k1)):
            out[k][t] = val
    out["loglik"] = ll
    out["state"] = {"x": [x0, x1], "p": [p00, p01, p11]}
    return out


def loglik(y: np.ndarray, q: float, r: float) -> float:
    """`run(...)["loglik"]` without storing the rows: the auto-tune calls it hundreds of times."""
    y = np.asarray(y, dtype=float)
    x0, x1 = y[1], y[1] - y[0]
    p00, p01, p11 = r, r, 2 * r
    ll = 0.0
    for t in range(2, len(y)):
        a0 = x0 + x1
        b00 = p00 + 2 * p01 + p11 + q / 3
        b01 = p01 + p11 + q / 2
        b11 = p11 + q
        s = b00 + r
        k0, k1 = b00 / s, b01 / s
        v = y[t] - a0
        x0, x1 = a0 + k0 * v, x1 + k1 * v
        p00, p01, p11 = b00 - k0 * b00, b01 - k0 * b01, b11 - k1 * b01
        ll += -0.5 * (math.log(2 * math.pi * s) + v * v / s)
    return ll


def steady_state(q: float, r: float) -> dict[str, Any]:
    """The gain the filter settles on, from the discrete algebraic Riccati equation (scipy)."""
    from scipy.linalg import solve_discrete_are

    p_pred = solve_discrete_are(F.T, H.T, q * QS, np.array([[r]]))  # a priori covariance
    s = float((H @ p_pred @ H.T)[0, 0]) + r
    k = (p_pred @ H.T / s).ravel()
    return {"k0": float(k[0]), "k1": float(k[1]), "pred_var": float(p_pred[0, 0]), "s": s}


def tune(y: np.ndarray) -> dict[str, Any]:
    """Maximum-likelihood q and r on the observations `y` (innovations log-likelihood, L-BFGS-B on log q, log r, three starts).

    The bounds keep q and r within 1e-14 .. 10 of the variance of one-step changes; `at_bound` says an estimate sits on one
    (a series with no trend noise at all puts q on the floor, which is a finding, not an error)."""
    from scipy.optimize import minimize

    y = np.asarray(y, dtype=float)
    d = np.diff(y)
    s2 = float(np.var(d))
    if len(y) < 30 or not s2 > 0:
        raise ValueError("need 30+ observations with some movement to tune")
    lo = np.log([s2 * 1e-14, s2 * 1e-8])  # q floor, r floor
    hi = np.log([s2 * 10, s2 * 10])
    best = None
    for fq, fr in ((1e-3, 0.3), (1e-1, 0.05), (1e-5, 0.5)):
        x0 = np.clip(np.log([s2 * fq, s2 * fr]), lo + 1e-6, hi - 1e-6)
        res = minimize(lambda th: -loglik(y, math.exp(th[0]), math.exp(th[1])), x0, method="L-BFGS-B",
                       bounds=list(zip(lo, hi, strict=True)))
        if best is None or res.fun < best.fun:
            best = res
    q, r = math.exp(best.x[0]), math.exp(best.x[1])
    at = [bool(abs(best.x[i] - lo[i]) < 1e-3 or abs(best.x[i] - hi[i]) < 1e-3) for i in (0, 1)]
    return {"q": q, "r": r, "loglik": -float(best.fun), "n": len(y), "at_bound": {"q": at[0], "r": at[1]}}


def forecast(state: dict[str, Any], q: float, r: float, h: int = HORIZON) -> dict[str, list[float]]:
    """h steps ahead from a state: mean level and the sd of the next observation (state variance + r)."""
    x0, x1 = state["x"]
    p00, p01, p11 = state["p"]
    mean, sd = [], []
    for k in range(1, h + 1):
        p00, p01, p11 = p00 + 2 * p01 + p11 + q / 3, p01 + p11 + q / 2, p11 + q
        mean.append(x0 + k * x1)
        sd.append(math.sqrt(p00 + r))
    return {"mean": mean, "sd": sd}


# ── the series behind the page ─────────────────────────────────────────────────────────────────────────────────────────

# the picker: crypto trades live on a Binance socket; everything else replays its last session while its market is shut
SYMBOLS: list[tuple[str, str, str]] = [
    ("BINANCE:BTCUSDT", "Bitcoin", "Crypto"), ("BINANCE:ETHUSDT", "Ethereum", "Crypto"),
    ("BINANCE:SOLUSDT", "Solana", "Crypto"), ("BINANCE:ADAUSDT", "Cardano", "Crypto"),
    ("BINANCE:AVAXUSDT", "Avalanche", "Crypto"),
    ("IDX:BBCA", "Bank Central Asia", "IDX"), ("IDX:BBRI", "Bank Rakyat Indonesia", "IDX"),
    ("IDX:BMRI", "Bank Mandiri", "IDX"), ("IDX:TLKM", "Telkom Indonesia", "IDX"), ("IDX:ASII", "Astra International", "IDX"),
    ("IDX:COMPOSITE", "IHSG", "IDX"),
    ("NASDAQ:NVDA", "Nvidia", "US"), ("NASDAQ:AAPL", "Apple", "US"), ("NASDAQ:TSLA", "Tesla", "US"),
    ("NASDAQ:QQQ", "Invesco QQQ", "US"), ("AMEX:SPY", "SPDR S&P 500", "US"),
    ("FX:EURUSD", "EUR/USD", "Forex"), ("FX:USDJPY", "USD/JPY", "Forex"), ("FX:USDIDR", "USD/IDR", "Forex"),
    ("COMEX:GC1!", "Gold", "Commodities"), ("NYMEX:CL1!", "WTI crude", "Commodities"),
]
_BARS_TTL = 20.0
_bars_cache: dict[tuple[str, str], tuple[float, pd.DataFrame, str]] = {}
_NAMES = {s: n for s, n, _ in SYMBOLS}


def known(symbol: str) -> bool:
    return symbol in _NAMES


def _fetch(symbol: str, tf: str, days: float) -> tuple[pd.DataFrame, str]:
    """Closed bars for `symbol` (LSE Data when keyed, else the free source) and the source's name."""
    from edgewise.data.market import load_ohlcv

    t0 = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)
    start = t0.strftime("%Y-%m-%dT%H:%M:%S") if symbol.startswith("BINANCE:") else t0.strftime("%Y-%m-%d")
    try:
        from edgewise.data import lse  # the key may not be set; the module may not exist yet

        if lse.available():
            df, src = lse.bars(symbol, tf, start=start)
            if df is not None and len(df):
                return df, src
    except Exception as e:  # noqa: BLE001 - any LSE trouble falls back to the free source
        log.debug("LSE bars failed for %s, using the free source: %s", symbol, e)
    df = load_ohlcv(symbol, tf, start=start)
    return df, "Binance" if symbol.startswith("BINANCE:") else "Yahoo Finance"


def _bars(symbol: str, tf: str, days: float) -> tuple[pd.DataFrame, str]:
    key = (symbol, tf)
    hit = _bars_cache.get(key)
    if hit and time.monotonic() - hit[0] < _BARS_TTL:
        return hit[1], hit[2]
    df, src = _fetch(symbol, tf, days)
    _bars_cache[key] = (time.monotonic(), df, src)
    return df, src


_TF_S = {"1s": 1, "1m": 60, "5m": 300, "15m": 900, "1h": 3600, "1d": 86400}


def _closed(df: pd.DataFrame, tf: str) -> pd.DataFrame:
    """Drop the bar still forming: a bar is closed only when its open time + one bar has passed."""
    if df.empty:
        return df
    now = pd.Timestamp.now(tz="UTC")
    if df.index[-1] + pd.Timedelta(seconds=_TF_S[tf]) > now:
        return df.iloc[:-1]
    return df


def _ladder(symbol: str) -> list[tuple[str, float]]:
    """(bar size, days of history to ask for), shortest first. Yahoo: 1m only 7 days, 5m 60 days."""
    if symbol.startswith("BINANCE:") and not symbol.endswith(".P"):
        return [("1s", 0.008), ("1m", 1.0)]
    if symbol.startswith("BINANCE:"):
        return [("1m", 1.0)]
    return [("1m", 6.0), ("5m", 40.0), ("1d", 800.0)]


def windows(index: pd.DatetimeIndex, tf: str, need: int = HIST + REPLAY, floor: int = 200) -> list[tuple[int, int]]:
    """[lo, hi) slices of the bars, newest first, each a run with no gap (a gap = more than 3 bars and more than 3 hours: a night
    or a weekend, where a price jumps for reasons the filter should not learn from; a lunch break such as Jakarta's stays
    inside a run) and of `need` bars or the whole run if shorter
    (at least `floor`). A run of 2 x need or more also gives the older windows in it. Daily bars have no gap rule."""
    n = len(index)
    if tf == "1d" or n == 0:
        runs = [(0, n)]
    else:
        brk = np.flatnonzero(np.diff(index.to_numpy("datetime64[ns]").astype("int64")) > max(3 * _TF_S[tf], 3 * 3600) * 1_000_000_000) + 1
        edges = [0, *brk.tolist(), n]
        runs = list(itertools.pairwise(edges))[::-1]
    out: list[tuple[int, int]] = []
    for lo, hi in runs:
        end = hi
        while end - lo >= floor and len(out) < 40:
            out.append((max(lo, end - need), end))
            end -= need
    return out


def series(symbol: str, session: int = 0) -> dict[str, Any]:
    """The page's data for one symbol: observations, the tuned q and r, the filtered history and the end state.

    Live (a bar closed in the last few steps): the last HIST observations. Closed market: one window of bars (`session` 0
    = the latest; see `windows`); the page replays its last REPLAY observations as ticks, one a second. The tune reads
    only the observations before the replay, so the replay is out of sample."""
    if not known(symbol):
        raise DataError(f"{symbol} is not in the Kalman list")
    err = ""
    for tf, days in _ladder(symbol):
        try:
            df, src = _bars(symbol, tf, days)
        except DataError as e:
            err = str(e)
            continue
        df = _closed(df, tf)
        if len(df) >= 60:
            age = (pd.Timestamp.now(tz="UTC") - df.index[-1]).total_seconds()
            live = tf != "1d" and age <= max(10 * _TF_S[tf], 600)
            wins = [] if live else windows(df.index, tf)
            if live and windows(df.index, tf, HIST, 60):
                break
            if wins:
                break
    else:
        raise DataError(err or f"{symbol}: too few bars to filter")
    step = _TF_S[tf]
    if live:
        lo, hi = windows(df.index, tf, HIST, 60)[0]
        session, nwin, replay = 0, 0, 0
    else:
        session = max(0, min(int(session), len(wins) - 1))
        lo, hi = wins[session]
        nwin, replay = len(wins), min(REPLAY, (hi - lo) // 3)
    win = df.iloc[lo:hi]
    close = win["close"].to_numpy(float)
    if not (close > 0).all():
        raise DataError(f"{symbol}: bars with a zero price, not used")
    p0 = float(close[0])
    y = 1e4 * np.log(close / p0)
    hist_n = len(y) - replay
    fit = tune(y[:hist_n])
    f = run(y[:hist_n], fit["q"], fit["r"])
    return {
        "symbol": symbol, "name": _NAMES[symbol], "source": src, "tf": tf, "step_s": step, "live": live,
        "last_bar": df.index[-1], "age_s": round(age), "sessions": nwin, "session": session, "p0": p0, "hist_n": hist_n,
        "t": [int(ts.timestamp()) for ts in win.index], "price": close.tolist(), "y": y.tolist(),
        "params": {"q": fit["q"], "r": fit["r"], "loglik": fit["loglik"], "n": fit["n"], "at_bound": fit["at_bound"],
                   "from": win.index[0], "to": win.index[hist_n - 1]},
        "filtered": {k: f[k].tolist() for k in ("level", "trend", "p00", "pred", "pred_var", "s", "v", "k0", "k1")},
        "state": f["state"], "forecast": forecast(f["state"], fit["q"], fit["r"]),
    }
