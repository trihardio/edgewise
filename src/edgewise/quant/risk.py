"""Risk profile of one daily price series: the numbers behind Quant → Risk (added 2026-12-05, round 9).

- Value at Risk and expected shortfall, historical and normal, plus a breach count of a rolling one-day 99% VaR
  (Kupiec's test). Vault: "Value at Risk and Expected Shortfall".
- Drawdown: the underwater curve, the deepest fall, the longest time under water, and the deepest fall seen over
  the last 1, 3, 5 and 10 years (a longer history almost always shows a deeper one). Vault: "Maximum Drawdown and
  Time Under Water".
- Beta against a benchmark on weekly returns (daily closes of different markets are not simultaneous), its rolling
  52-week drift, and beta and correlation in the benchmark's worst weeks. Vault: "CAPM and Beta".
- Three volatility estimators on the same returns: an equal-weight 21-day window, EWMA (RiskMetrics λ 0.94) and
  GARCH(1,1). Vault: "Volatility Estimators", "Stochastic Models".
- The random walk's √n rule measured on the asset (variance ratios), and last year's path against the √n cone that
  was known at its start. Vault: "Random Walk", "Variance Ratio and Hurst".
Every number uses closes only; nothing here forecasts direction.
"""

from __future__ import annotations

from math import log, sqrt
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

from edgewise.backtest.metrics import underwater_days
from edgewise.data.market import DataError
from edgewise.quant.stochastic import fit_garch, garch_var

LAMBDA = 0.94  # RiskMetrics (J.P. Morgan 1996) daily decay
HORIZONS = (1, 2, 5, 10, 21, 63, 126, 252)


def _pts(s: pd.Series, every: int = 1, nd: int = 3) -> list[list[float]]:
    s = s.dropna().iloc[::-1].iloc[::every].iloc[::-1]  # thin from the end so the last value is always kept
    return [[int(pd.Timestamp(t).timestamp()), round(float(v), nd)] for t, v in s.items()]


def _day(close: pd.Series) -> pd.Series:
    close = close.dropna()
    idx = pd.DatetimeIndex(close.index)
    close.index = (idx.tz_localize(None) if idx.tz else idx).normalize()
    return close[~close.index.duplicated(keep="last")]


def ann_factor(r: pd.Series) -> int:
    return 365 if (pd.DatetimeIndex(r.index).dayofweek >= 5).mean() > 0.1 else 252  # crypto trades every day


def var_es(r: pd.Series) -> dict[str, Any]:
    """One-day VaR and expected shortfall of daily % returns, as positive losses. Historical = read off the returns;
    normal = from their mean and sigma. Breaches: a rolling 250-day historical 99% VaR known the day before."""
    x = r.to_numpy()
    mu, sd = float(x.mean()), float(x.std(ddof=1))

    def hist_var(a: float) -> float:
        return -float(np.quantile(x, 1 - a))

    def hist_es(a: float) -> float:
        return -float(x[x <= np.quantile(x, 1 - a)].mean())

    def norm_var(a: float) -> float:
        return -(mu + sd * float(norm.ppf(1 - a)))

    def norm_es(a: float) -> float:
        return -mu + sd * float(norm.pdf(norm.ppf(a))) / (1 - a)

    levels = [{"level": a, "var_hist": hist_var(a), "var_normal": norm_var(a), "es_hist": hist_es(a), "es_normal": norm_es(a)}
              for a in (0.95, 0.975, 0.99)]
    line = -r.rolling(250).quantile(0.01).shift(1)  # yesterday's 99% VaR, from the 250 days before
    test = pd.concat({"r": r, "var": line}, axis=1).dropna()
    hits = test["r"] < -test["var"]
    n, k, p = len(test), int(hits.sum()), 0.01
    if 0 < k < n:
        lr = -2 * (k * log(p) + (n - k) * log(1 - p) - k * log(k / n) - (n - k) * log(1 - k / n))
    else:
        lr = -2 * n * log(1 - p) if k == 0 else float("inf")
    breach_years = hits.groupby(hits.index.year).agg(["sum", "count"])
    return {
        "levels": levels, "mean": mu, "sigma": sd,
        "breaches": {"days": n, "hits": k, "expected": n * p, "kupiec_p": float(chi2.sf(lr, 1)),
                     "by_year": [{"year": int(y), "hits": int(s), "days": int(c)} for y, (s, c) in breach_years.iterrows()],
                     "series": _pts(test["var"].mul(-1), every=2, nd=2), "hit_dates": [d.date().isoformat() for d in hits[hits].index]},
    }


def drawdown(close: pd.Series) -> dict[str, Any]:
    dd = close / close.cummax() - 1
    t_low = dd.idxmin()
    peak_t = close.loc[:t_low].idxmax()
    after = close.loc[t_low:]
    rec = after[after >= close.loc[peak_t]]
    last = close.index[-1]
    by_years = []
    for y in (1, 3, 5, 10):
        part = close.loc[last - pd.DateOffset(years=y):]
        if len(part) > 20 and part.index[0] > close.index[0]:
            by_years.append({"years": y, "max_dd": 100 * float((part / part.cummax() - 1).min())})
    by_years.append({"years": None, "max_dd": 100 * float(dd.min())})
    spell = dd.iloc[::-1]
    age = int((spell < 0).cumprod().sum())  # sessions since the last peak
    return {
        "max_dd": 100 * float(dd.min()), "peak": peak_t.date().isoformat(), "trough": t_low.date().isoformat(),
        "recovered": rec.index[0].date().isoformat() if len(rec) else None,
        "longest_underwater_days": underwater_days(close), "now": 100 * float(dd.iloc[-1]), "now_sessions": age,
        "by_years": by_years, "series": _pts(dd * 100, every=max(1, len(dd) // 900), nd=2),
    }


def beta(asset: pd.Series, bench: pd.Series) -> dict[str, Any]:
    """Weekly (Friday close) returns, %. OLS slope = Cov / Var."""
    w = pd.concat({"a": asset.resample("W-FRI").last(), "b": bench.resample("W-FRI").last()}, axis=1).dropna()
    r = w.pct_change().dropna() * 100
    if len(r) < 60:
        raise DataError("Beta needs at least 60 weeks of both series.")

    def fit(d: pd.DataFrame) -> dict[str, float]:
        b = float(d["a"].cov(d["b"]) / d["b"].var())
        c = float(d["a"].corr(d["b"]))
        return {"beta": b, "alpha": float(d["a"].mean() - b * d["b"].mean()), "corr": c, "r2": c * c, "n": len(d)}

    last2 = r.iloc[-104:]
    roll = (r["a"].rolling(52).cov(r["b"]) / r["b"].rolling(52).var()).dropna()
    cut = r["b"].quantile(0.10)
    return {
        "recent": fit(last2), "full": fit(r), "since": r.index[0].date().isoformat(),
        "crash": {"worst": fit(r[r["b"] <= cut]), "rest": fit(r[r["b"] > cut]), "cut": float(cut)},
        "points": [[round(float(b), 3), round(float(a), 3)] for b, a in zip(last2["b"], last2["a"])],
        "rolling": _pts(roll, nd=3), "rolling_range": [float(roll.min()), float(roll.max())],
    }


def estimators(close: pd.Series, years: int = 3) -> dict[str, Any]:
    """Annualised %: equal-weight 21-day window, EWMA λ 0.94, GARCH(1,1) fitted on the whole history. Each value at
    day t uses returns up to t-1 (a forecast for day t), as the slide formulas write it."""
    r = np.log(close).diff().dropna()
    ann = ann_factor(r)
    x = r.to_numpy() - r.mean()
    hv = pd.Series(x, r.index).pow(2).rolling(21).mean().shift(1)
    ew = np.empty(len(x))
    ew[0] = x[:20].var()
    for i in range(1, len(x)):
        ew[i] = LAMBDA * ew[i - 1] + (1 - LAMBDA) * x[i - 1] ** 2
    g = fit_garch(x[-5000:])
    gv = garch_var(x[-5000:], g["omega"], g["alpha"], g["beta"], g["start"])[:-1]
    out = pd.DataFrame({"hv": np.sqrt(hv * ann) * 100, "ewma": np.sqrt(ew * ann) * 100}, index=r.index)
    out["garch"] = pd.Series(np.sqrt(gv * ann) * 100, r.index[-len(gv):])
    view = out.loc[out.index[-1] - pd.DateOffset(years=years):]
    falls = -view.diff()  # the equal-weight window drops off a cliff when a big day leaves it
    persistence = g["alpha"] + g["beta"]
    return {
        "ann": ann, "lambda": LAMBDA, "ewma_memory_days": 1 / (1 - LAMBDA),
        "garch": {"alpha": g["alpha"], "beta": g["beta"], "persistence": persistence,
                  "half_life_days": log(0.5) / log(persistence), "long_run": sqrt(g["long_run"] * ann) * 100},
        "now": {k: float(view[k].iloc[-1]) for k in ("hv", "ewma", "garch")},
        "biggest_daily_fall": {k: float(falls[k].max()) for k in ("hv", "ewma", "garch")},
        "series": {k: _pts(view[k], nd=2) for k in ("hv", "ewma", "garch")},
    }


def random_walk(close: pd.Series, years: int = 10) -> dict[str, Any]:
    """Spread of n-day log returns against σ1·√n (overlapping windows, last `years`), and the last 252 sessions'
    path against the √n cone built from the σ known on the day it started."""
    r = np.log(close).diff().dropna()
    r = r.loc[r.index[-1] - pd.DateOffset(years=years):]
    s1 = float(r.std(ddof=1))
    rows = []
    for n in HORIZONS:
        if len(r) > 5 * n:
            sn = float(r.rolling(n).sum().dropna().std(ddof=1))
            rows.append({"n": n, "measured": 100 * sn, "sqrt_rule": 100 * s1 * sqrt(n), "vr": (sn / (s1 * sqrt(n))) ** 2})
    lc = np.log(close)
    start = len(lc) - 253
    s0 = float(lc.diff().iloc[start - 252:start + 1].std(ddof=1))  # σ known at the start
    path = (lc.iloc[start:] - lc.iloc[start]) * 100
    steps = np.arange(len(path))
    return {
        "sigma_daily": 100 * s1, "rows": rows, "since": r.index[0].date().isoformat(),
        "cone": {"start": lc.index[start].date().isoformat(), "sigma_then": 100 * s0,
                 "path": [[int(k), round(float(v), 3)] for k, v in zip(steps, path)],
                 "outside_2sd": float((np.abs(path.to_numpy()) > 2 * 100 * s0 * np.sqrt(np.maximum(steps, 1))).mean() * 100),
                 "end": float(path.iloc[-1]), "end_band": 100 * s0 * sqrt(len(path) - 1)},
    }


def profile(close: pd.Series, bench: pd.Series | None, years: int = 10) -> dict[str, Any]:
    close = _day(close)
    if len(close) < 800:
        raise DataError("The risk profile needs at least 800 daily closes.")
    r = close.pct_change().dropna() * 100
    recent = r.loc[r.index[-1] - pd.DateOffset(years=years):]
    moves = recent
    out = {
        "since": close.index[0].date().isoformat(), "asof": close.index[-1].date().isoformat(), "n": len(recent),
        "var": var_es(recent), "drawdown": drawdown(close), "estimators": estimators(close), "random_walk": random_walk(close),
        "moves": _pts(moves, nd=2), "worst_day": {"date": moves.idxmin().date().isoformat(), "pct": float(moves.min())},
        "best_day": {"date": moves.idxmax().date().isoformat(), "pct": float(moves.max())},
    }
    if bench is not None:
        out["beta"] = beta(close, _day(bench))
    return out


BENCH = {"IHSG": "ES", "ETH": "BTC", "ES": "NQ"}  # anything else is set against the S&P 500; IDX stocks against the IHSG
SERIES = {"series", "moves", "path", "points", "rolling", "hit_dates", "spread", "p_roll"}  # chart lines, dropped for bots


def closes_any(key: str) -> pd.Series:
    """Daily closes of a Quant asset key (IHSG, ES, BTC...) or an IDX stock (IDX:BBRI)."""
    from edgewise.data.market import load_ohlcv
    from edgewise.quant import data

    return load_ohlcv(key, "1d", "2005-01-01")["close"] if ":" in key else data.closes(data.asset(key)[1])


def numbers(o: Any) -> Any:
    """The same result without its chart lines."""
    if isinstance(o, dict):
        return {k: numbers(v) for k, v in o.items() if k not in SERIES}
    return [numbers(v) for v in o] if isinstance(o, list) else o


def for_asset(asset: str = "IHSG") -> dict[str, Any]:
    """VaR and expected shortfall with breaches, drawdown and time under water, weekly beta, three volatility
    estimators and the √n rule for a Quant asset key or an IDX stock (IDX:BBRI), numbers only."""
    from edgewise.quant import data

    key = asset.strip().upper()
    bench = "IHSG" if ":" in key else BENCH.get(key, "ES")
    return {"key": key, "bench": bench, **numbers(profile(closes_any(key), data.closes(data.asset(bench)[1])))}
