"""Return statistics on a series of daily closes. Pure functions: no network, no clock."""

from __future__ import annotations

from math import erf, sqrt
from typing import Any

import numpy as np
import pandas as pd

OFFSETS = (("1W", pd.DateOffset(weeks=1)), ("1M", pd.DateOffset(months=1)), ("3M", pd.DateOffset(months=3)),
           ("1Y", pd.DateOffset(years=1)))
HORIZONS = ("1D", "1W", "1M", "3M", "YTD", "1Y")


def _phi(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


def _pct(now: float, then: float) -> float | None:
    return None if not np.isfinite(then) or then == 0 else float((now / then - 1) * 100)


def distribution(close: pd.Series, days: int = 1500, bins: int = 60) -> dict[str, Any]:
    """Histogram of the last `days` daily returns (%) against a normal curve with the same mean and sigma."""
    r = (close.pct_change().dropna() * 100).iloc[-days:]
    if len(r) < 60:
        raise ValueError("Need at least 60 daily returns for a distribution.")
    n, mu, sd = len(r), float(r.mean()), float(r.std())
    edges = np.linspace(float(r.min()), float(r.max()), bins + 1)
    counts, _ = np.histogram(r, edges)
    cdf = [_phi((e - mu) / sd) for e in edges]
    z, last = (r - mu) / sd, float(r.iloc[-1])
    return {
        "n": n, "since": r.index[0].date().isoformat(), "asof": r.index[-1].date().isoformat(),
        "mean": mu, "sigma": sd, "skew": float(r.skew()), "kurtosis": float(r.kurt()),  # kurt() is excess kurtosis
        "beyond2": float((z.abs() > 2).mean() * 100), "beyond3": float((z.abs() > 3).mean() * 100),
        "normal2": 2 * (1 - _phi(2)) * 100, "normal3": 2 * (1 - _phi(3)) * 100,
        "last": last, "last_pct": float((r < last).mean() * 100),
        "edges": np.round(edges, 4).tolist(), "counts": counts.tolist(),
        "normal": [round((cdf[i + 1] - cdf[i]) * n, 2) for i in range(bins)],  # expected days per bin
    }


def horizon_returns(close: pd.Series) -> dict[str, float | None]:
    """% change to the last close from: the bar before, calendar offsets back, and the previous year's last close."""
    t, last = close.index[-1], float(close.iloc[-1])
    out: dict[str, float | None] = {"1D": _pct(last, float(close.iloc[-2])) if len(close) > 1 else None}
    for key, off in OFFSETS:
        out[key] = _pct(last, float(close.asof(t - off)))  # asof: the last close on or before that date
    prior = close[close.index.year < t.year]
    out["YTD"] = _pct(last, float(prior.iloc[-1])) if len(prior) else None
    return {k: out[k] for k in HORIZONS}


def _year_path(close: pd.Series, year: int) -> pd.Series | None:
    """Cumulative % change through one calendar year, from the previous year's last close, by day of year 1..365."""
    prior, s = close[close.index.year < year], close[close.index.year == year]
    if prior.empty or s.empty:
        return None
    path = (s / float(prior.iloc[-1]) - 1) * 100
    path.index = path.index.day_of_year
    return path[~path.index.duplicated(keep="last")]


def seasonality(close: pd.Series, years: int) -> dict[str, Any]:
    """Averages over the last `years` full calendar years; the current year is shown beside them, never inside them."""
    t = close.index[-1]
    cur = int(t.year)
    first = max(cur - years, int(close.index[0].year) + 1)  # a year needs the close before it
    win = list(range(first, cur))
    if not win:
        raise ValueError("Need at least one full calendar year of history for seasonality.")
    me = close.resample("ME").last().dropna()
    mret = me.pct_change() * 100
    cell = {(d.year, d.month): float(v) for d, v in mret.items() if np.isfinite(v)}
    yend = close.groupby(close.index.year).last()
    table = [{"year": y, "months": [cell.get((y, m)) for m in range(1, 13)],
              "total": _pct(float(yend[y]), float(yend[y - 1])) if y - 1 in yend.index else None}
             for y in [*win, cur]]
    by_month = []
    for m in range(1, 13):
        v = [cell[(y, m)] for y in win if (y, m) in cell]
        by_month.append({"avg": float(np.mean(v)) if v else None, "pos": sum(x > 0 for x in v), "n": len(v)})
    ranked = sorted((i for i in range(12) if by_month[i]["avg"] is not None), key=lambda i: by_month[i]["avg"])
    days = range(1, 366)
    paths = [p.reindex(days).ffill().fillna(0.0) for y in win if (p := _year_path(close, y)) is not None]
    avg = np.mean(paths, axis=0)
    now = _year_path(close, cur)
    r = close.pct_change().dropna() * 100
    r = r[(r.index.year >= first) & (r.index.year < cur)]
    dow = [{"day": d, "avg": float(g.mean()), "pos": float((g > 0).mean() * 100), "n": len(g)}
           for d, g in r.groupby(r.index.day_of_week)]
    doy = min(int(t.day_of_year), 365)
    return {
        "asof": t.date().isoformat(), "years": [win[0], win[-1]], "current": cur, "month": int(t.month),
        "by_month": by_month, "best": ranked[-1], "worst": ranked[0],
        "ytd": float(now.iloc[-1]) if now is not None else None, "seasonal_today": float(avg[doy - 1]),
        "table": table[::-1],  # newest year first
        "path": {"avg": np.round(avg, 3).tolist(),
                 "now": [[int(d), round(float(v), 3)] for d, v in now.items()] if now is not None else []},
        "dow": dow,
    }
