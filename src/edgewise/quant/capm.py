"""CAPM numbers for one asset against a benchmark: beta, Jensen's alpha, R-squared, residual volatility.

Pure functions on close series (no network except `profile`). Returns are measured on the dates BOTH series traded,
so a day the asset did not trade becomes one longer return for both, never a fake zero. Every rolling value at date t
uses returns up to and including t, nothing later (tested in tests/test_capm.py)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

PERIODS = 252  # trading days a year; use 365 for crypto


def align_returns(asset: pd.Series, bench: pd.Series) -> pd.DataFrame:
    """Simple returns of both closes on their common dates. Columns: asset, bench."""
    both = pd.concat({"asset": asset, "bench": bench}, axis=1, sort=True).dropna()
    return both.pct_change().dropna()


def rolling_capm(asset: pd.Series, bench: pd.Series, window: int = 252, rf: float = 0.0,
                 periods: int = PERIODS) -> pd.DataFrame:
    """Trailing-`window` CAPM regression of the asset's excess returns on the benchmark's.

    rf is an annual rate (0.04 = 4%), spread evenly over `periods` (shortcut: no compounding; fine below 10%).
    Columns: beta, alpha (Jensen's, annualised, as a fraction), r2, resid_vol (annualised, as a fraction).
    The first `window - 1` rows are NaN: no value is shown on a short window."""
    r = align_returns(asset, bench)
    ea, eb = r["asset"] - rf / periods, r["bench"] - rf / periods
    ra, rb = ea.rolling(window), eb.rolling(window)
    var_a, var_b, cov = ra.var(), rb.var(), ra.cov(eb)
    beta = cov / var_b
    resid = (var_a - beta**2 * var_b).clip(lower=0)  # variance the benchmark does not explain
    return pd.DataFrame({
        "beta": beta,
        "alpha": (ra.mean() - beta * rb.mean()) * periods,
        "r2": cov**2 / (var_a * var_b),
        "resid_vol": np.sqrt(resid * periods),
    })


def expected_return(beta: float, rf: float, premium: float) -> float:
    """CAPM: E[R] = rf + beta x market premium (all annual fractions). A point on the security market line."""
    return rf + beta * premium


def _day(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    # Bars are stamped at local midnight, then converted to UTC (Jakarta 00:00 is 17:00 the day before). Half a day
    # forward, then floor, lands every exchange's bar on its own calendar date.
    return (idx + pd.Timedelta(hours=12)).tz_localize(None).normalize()


def profile(symbol: str, benchmark: str, window: int = 252, rf: float = 0.0, premium: float | None = None,
            start: str | None = None, periods: int = PERIODS) -> dict[str, Any]:
    """Latest CAPM profile of `symbol` against `benchmark` (TradingView-style symbols, daily bars)."""
    from edgewise.data.market import DataError, load_ohlcv

    if start is None:  # the loader's default range is shorter than a 252-bar window: ask for the window plus slack
        start = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=int(window * 1.6) + 60)).strftime("%Y-%m-%d")
    closes = {}
    for name, sym in (("asset", symbol), ("bench", benchmark)):
        c = load_ohlcv(sym, "1d", start=start)["close"]
        c.index = _day(c.index)
        closes[name] = c[~c.index.duplicated(keep="last")]
    roll = rolling_capm(closes["asset"], closes["bench"], window, rf, periods).dropna()
    if roll.empty:
        raise DataError(f"{symbol} and {benchmark} share fewer than {window + 1} daily bars.")
    last = roll.iloc[-1]
    r = align_returns(closes["asset"], closes["bench"]).iloc[-window:]
    # standard error of beta: sqrt((1 - r2) / (n - 2)) x sd(asset) / sd(bench)
    se = float(np.sqrt(max(1 - last["r2"], 0.0) / (window - 2)) * r["asset"].std() / r["bench"].std())
    out = {"symbol": symbol, "benchmark": benchmark, "asof": roll.index[-1].date().isoformat(), "window": window,
           "beta": float(last["beta"]), "beta_se": se, "alpha": float(last["alpha"]), "r2": float(last["r2"]),
           "resid_vol": float(last["resid_vol"]), "expected_return": None}
    if premium is not None:
        out["expected_return"] = expected_return(out["beta"], rf, premium)
    return out
