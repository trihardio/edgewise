"""Time-series diagnostics: is there structure in a price or a spread that a strategy could use?

Five tests, each with the reading a trader needs (vault: Time-Series Tests for Trading):
- ADF (Augmented Dickey-Fuller): does the series drift with no pull back (unit root)? Rejecting = it reverts.
- Ljung-Box: autocorrelation across many lags at once. On returns = usable direction; on squared returns =
  volatility clustering (why GARCH exists).
- Jarque-Bera: skewness and kurtosis against a normal. Big samples reject everything, so the size of the excess
  kurtosis is reported beside the p value.
- Variance ratio (Lo-MacKinlay, heteroskedasticity-robust): do q-bar returns vary more (trend) or less (reversion)
  than q times the one-bar variance? Hurst exponent as the descriptive number beside it.
- Engle-Granger and Johansen: is a pair or a basket cointegrated, so its spread reverts?

statsmodels supplies the reference statistics and critical-value tables (MacKinnon for ADF and Engle-Granger,
Osterwald-Lenum for Johansen). Pure functions on arrays and Series: no network, no clock.
"""

from __future__ import annotations

import warnings
from math import log
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.stats.stattools import jarque_bera as _jb
from statsmodels.tsa.stattools import adfuller, coint
from statsmodels.tsa.vector_ar.vecm import coint_johansen

ALPHA = 0.05
VR_LAGS = (2, 5, 10, 20)


def _f(x: Any) -> float | None:
    x = float(np.real(x))  # Johansen's eigen-solver can return a zero imaginary part
    return x if np.isfinite(x) else None


def _clean(x: Any) -> np.ndarray:
    a = np.asarray(x, float)
    return a[np.isfinite(a)]


# ── single-series tests ──────────────────────────────────────
def adf(x: Any, regression: str = "c") -> dict[str, Any]:
    """ADF on a level (log price or spread). Lags chosen by AIC. `unit_root` is True when the null is NOT rejected
    at 5%: the series wanders, so mean-reversion trading on its level has no anchor. Low power: a failure to reject on
    a short sample proves little."""
    a = _clean(x)
    if len(a) < 50:
        raise ValueError("ADF needs at least 50 values.")
    stat, p, lags, nobs, crit, _ = adfuller(a, regression=regression, autolag="AIC", result_object=False)
    return {"stat": _f(stat), "p": _f(p), "lags": int(lags), "n": int(nobs),
            "crit5": _f(crit["5%"]), "unit_root": bool(p >= ALPHA)}


def ljung_box(r: Any, lags: int = 10, fitted: int = 0) -> dict[str, Any]:
    """Ljung-Box Q over lags 1..`lags`. `fitted` = parameters of the model whose residuals these are: the degrees of
    freedom drop by that many, or the test rejects too rarely."""
    a = _clean(r)
    if len(a) <= lags + fitted + 10:
        raise ValueError("Too few values for Ljung-Box at this lag.")
    out = acorr_ljungbox(a, lags=[lags], model_df=fitted, return_df=True)
    q, p = float(out["lb_stat"].iloc[0]), float(out["lb_pvalue"].iloc[0])
    return {"q": _f(q), "p": _f(p), "lags": lags, "df": lags - fitted, "structure": bool(p < ALPHA)}


def vol_scaled(r: Any, lam: float = 0.94, warmup: int = 20) -> np.ndarray:
    """Returns divided by a causal EWMA volatility (RiskMetrics lambda 0.94, from returns before each bar only).
    Ljung-Box on raw returns is fooled by volatility clustering: on simulated GARCH random walks it rejected 78.5%
    against 4.0% on scaled returns (measured 2026-11-27, vault: 2026-11-27 Time-series tests on IDX)."""
    a = _clean(r)
    if len(a) <= warmup + 10:
        raise ValueError("Too few returns to scale by volatility.")
    v = np.empty(len(a))
    v[warmup] = np.mean(a[:warmup] ** 2)
    for t in range(warmup + 1, len(a)):
        v[t] = lam * v[t - 1] + (1 - lam) * a[t - 1] ** 2
    s = np.sqrt(v[warmup:])
    return np.where(s > 0, a[warmup:] / np.where(s > 0, s, 1), 0.0)


def jarque_bera(r: Any) -> dict[str, Any]:
    """JB = T/6 (S^2 + (K-3)^2 / 4), chi-squared with 2 df. `excess_kurtosis` = K - 3 (0 for a normal)."""
    a = _clean(r)
    if len(a) < 30:
        raise ValueError("Jarque-Bera needs at least 30 values.")
    stat, p, skew, kurt = _jb(a)
    return {"stat": _f(stat), "p": _f(p), "skew": _f(skew), "excess_kurtosis": _f(kurt - 3),
            "normal": bool(p >= ALPHA), "n": len(a)}


def variance_ratio(logp: Any, q: int) -> dict[str, Any]:
    """Lo-MacKinlay (1988) variance ratio of overlapping q-bar log returns, with the heteroskedasticity-robust z*.
    VR above 1 = returns persist (trend), below 1 = they reverse; z* is N(0,1) under a random walk."""
    x = _clean(logp)
    nq = len(x) - 1
    if nq < 4 * q:
        raise ValueError(f"Variance ratio at q={q} needs at least {4 * q + 1} prices.")
    d = np.diff(x)
    mu = (x[-1] - x[0]) / nq
    a = d - mu
    var1 = float(np.sum(a * a) / (nq - 1))
    m = q * (nq - q + 1) * (1 - q / nq)
    varq = float(np.sum((x[q:] - x[:-q] - q * mu) ** 2) / m)
    vr = varq / var1
    den = float(np.sum(a * a)) ** 2
    theta = sum((2 * (q - j) / q) ** 2 * nq * float(np.sum(a[j:] ** 2 * a[:-j] ** 2)) / den for j in range(1, q))
    z = float(np.sqrt(nq) * (vr - 1) / np.sqrt(theta)) if theta > 0 else float("nan")
    return {"q": q, "vr": _f(vr), "z": _f(z), "p": _f(2 * norm.sf(abs(z))) if np.isfinite(z) else None}


def hurst(logp: Any, max_lag: int = 100) -> float | None:
    """Hurst exponent from how the spread of tau-bar changes scales with tau: 0.5 random walk, above trending, below
    mean reverting. shortcut: the variance-scaling estimate is biased on short samples; read it beside the variance
    ratio's z, never alone."""
    x = _clean(logp)
    lags = np.unique(np.linspace(2, min(max_lag, len(x) // 4), 20).astype(int))
    if len(lags) < 5:
        return None
    sd = np.array([np.std(x[k:] - x[:-k]) for k in lags])
    ok = sd > 0
    return _f(np.polyfit(np.log(lags[ok]), np.log(sd[ok]), 1)[0]) if ok.sum() >= 5 else None


def half_life(spread: Any) -> float | None:
    """Bars for a gap from the spread's mean to halve, from s[t+1] = a + b s[t]. None when b is not inside (0, 1)."""
    s = _clean(spread)
    if len(s) < 30:
        return None
    b = float(np.polyfit(s[:-1], s[1:], 1)[0])
    if not 0 < b < 1 or log(0.5) / log(b) > len(s) / 2:  # a half-life past half the history is drift, not a pull
        return None
    return log(0.5) / log(b)


# ── one asset: every single-series test, with the trader's reading ──
def profile(close: pd.Series, bars: int = 1500, lags: int = 10) -> dict[str, Any]:
    """All single-series tests on the last `bars` closes (daily or intraday) and a plain reading of each."""
    c = close.dropna()
    c = c[c > 0].iloc[-bars:]
    if len(c) < 120:
        raise ValueError("Need at least 120 closes for the time-series tests.")
    x = np.log(c.to_numpy(float))
    r = np.diff(x)
    out: dict[str, Any] = {
        "n": len(r), "since": str(c.index[0])[:10], "asof": str(c.index[-1])[:10],
        "adf_price": adf(x), "adf_returns": adf(r),
        # returns are tested after scaling by volatility, or clustering alone makes them look predictable
        "lb_returns": ljung_box(vol_scaled(r), lags), "lb_returns_raw": ljung_box(r, lags),
        "lb_squared": ljung_box(r * r, lags),
        "jb": jarque_bera(r),
        "vr": [variance_ratio(x, q) for q in VR_LAGS if len(x) > 4 * q],
        "hurst": hurst(x),
    }
    out["readings"] = readings(out)
    out["regime"] = regime(out)
    return out


def regime(p: dict[str, Any]) -> str:
    """trending / mean-reverting / random walk, from the variance ratios significant at 5%."""
    sig = [v for v in p["vr"] if v["p"] is not None and v["p"] < ALPHA]
    if not sig:
        return "random walk"
    up = sum(v["vr"] > 1 for v in sig)
    return "trending" if up > len(sig) - up else "mean-reverting"


def readings(p: dict[str, Any]) -> list[dict[str, str]]:
    """One line per test: what it found and what it means for a trade."""
    lb, sq, jb, ap = p["lb_returns"], p["lb_squared"], p["jb"], p["adf_price"]
    k = jb["excess_kurtosis"] or 0.0
    rg = regime(p)
    vr_txt = ", ".join(f"VR({v['q']}) {v['vr']:.2f}" for v in p["vr"] if v["vr"] is not None)
    return [
        {"test": "ADF on price", "result": f"t {ap['stat']:.2f}, p {ap['p']:.2f}",
         "meaning": ("Unit root not rejected: price wanders with no anchor. Do not fade its level; trade a spread "
                     "or a trend instead." if ap["unit_root"] else
                     "Unit root rejected: price is pulled back to a mean over this window. Fading extremes has an "
                     "anchor here.")},
        {"test": "Ljung-Box on returns", "result": f"Q {lb['q']:.1f}, p {lb['p']:.3f}, {lb['lags']} lags, volatility-scaled",
         "meaning": ("Returns carry autocorrelation: the recent path says something about the next bars."
                     if lb["structure"] else
                     "No usable autocorrelation in returns: yesterday's move does not predict today's.")},
        {"test": "Ljung-Box on squared returns", "result": f"Q {sq['q']:.1f}, p {sq['p']:.3f}",
         "meaning": ("Volatility clusters: calm follows calm and wild follows wild. Size stops and positions from "
                     "current volatility (ATR, GARCH), not a long-run average." if sq["structure"] else
                     "No volatility clustering found on this window.")},
        {"test": "Jarque-Bera", "result": f"skew {jb['skew']:.2f}, excess kurtosis {k:.1f}, p {jb['p']:.3f}",
         "meaning": (f"Tails fatter than a normal (excess kurtosis {k:.1f}): moves past 3 sigma happen far more often "
                     "than a normal allows. Expect gaps through stops; use Student t or bootstrap, not normal, "
                     "risk." if k > 1 else
                     "Close to normal on skew and kurtosis." if jb["normal"] else
                     f"Normality rejected, but the excess kurtosis is small ({k:.1f}).")},
        {"test": "Variance ratio", "result": f"{vr_txt}; Hurst {p['hurst']:.2f}" if p["hurst"] is not None else vr_txt,
         "meaning": {"trending": "Moves persist over several bars: trend and breakout entries fit this series.",
                     "mean-reverting": "Moves reverse over several bars: pullback and fade entries fit this series.",
                     "random walk": "No persistence or reversal beyond chance: an entry pattern alone has no "
                                    "statistical edge here; the edge must come from a filter (breadth, flow, news)."
                     }[rg]},
    ]


# ── pairs and baskets ────────────────────────────────────────
def engle_granger(y: Any, x: Any) -> dict[str, Any]:
    """Engle-Granger: regress y on x, ADF the residual with Engle-Granger (not plain ADF) critical values. The answer
    can change with which asset is y, so both directions are reported."""
    a, b = np.asarray(y, float), np.asarray(x, float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    if len(a) < 100:
        raise ValueError("Engle-Granger needs at least 100 common values.")
    out = {}
    for name, (u, v) in {"y_on_x": (a, b), "x_on_y": (b, a)}.items():
        stat, p, crit = coint(u, v, trend="c", autolag="AIC")
        beta = float(np.polyfit(v, u, 1)[0])
        out[name] = {"stat": _f(stat), "p": _f(p), "crit5": _f(crit[1]), "beta": beta,
                     "half_life": half_life(u - beta * v)}
    out["cointegrated"] = bool(min(out["y_on_x"]["p"], out["x_on_y"]["p"]) < ALPHA)
    return out


def johansen(df: pd.DataFrame, lags: int = 1, det_order: int = 0) -> dict[str, Any]:
    """Johansen trace and max-eigenvalue tests on log prices (columns = assets, 2 to 12). `rank` = number of
    cointegrating relations at 95% by the trace test (0 = nothing to trade). `lags` = lagged differences in the VECM;
    the rank is also reported for lags 1-3 because the test is sensitive to it."""
    d = np.log(df.dropna().astype(float))
    if d.shape[1] < 2 or d.shape[1] > 12:
        raise ValueError("Johansen needs 2 to 12 series.")
    if len(d) < 250:
        raise ValueError("Johansen needs at least 250 common bars.")

    def run(k: int) -> Any:
        with warnings.catch_warnings():  # near-singular systems give eigenvalues with a zero imaginary part
            warnings.simplefilter("ignore", np.exceptions.ComplexWarning)
            return coint_johansen(d.to_numpy(), det_order, k)

    j = run(lags)
    m = d.shape[1]

    def rank_of(res: Any) -> int:
        r = 0
        while r < m and res.lr1[r] > res.cvt[r, 1]:
            r += 1
        return r

    rank = rank_of(j)
    ev = np.real(j.evec)
    weights = (ev[:, 0] / ev[0, 0]).tolist()  # first (strongest) relation, normalised on the first asset
    spread = d.to_numpy() @ np.asarray(weights)
    return {
        "assets": list(d.columns), "n": len(d), "lags": lags, "rank": rank,
        "trace": [{"r": r, "stat": _f(j.lr1[r]), "crit95": _f(j.cvt[r, 1])} for r in range(m)],
        "max_eig": [{"r": r, "stat": _f(j.lr2[r]), "crit95": _f(j.cvm[r, 1])} for r in range(m)],
        "rank_by_lags": {k: rank_of(run(k)) for k in (1, 2, 3)},
        "weights": [_f(w) for w in weights],
        "half_life": half_life(spread) if rank else None,
        "spread_z": _f((spread[-1] - spread.mean()) / spread.std()) if rank else None,
    }


# ── a strategy's trades: may the Monte Carlo shuffle them? ────
def trade_series(r: Any, lags: int = 20) -> dict[str, Any] | None:
    """Bootstrap Monte Carlo assumes trades are independent and the R distribution has the tails it shows. Ljung-Box
    on the R series (in entry order) checks the first; Jarque-Bera sizes the second. None under 30 trades. 20 lags:
    at 5 lags the test caught streaks in 1 of 5 IDX strategies whose real drawdown beat the shuffle's 95th
    percentile, at 20 lags in 3 (measured 2026-11-27)."""
    a = _clean(r)
    if len(a) < 30:
        return None
    lb = ljung_box(a, min(lags, len(a) // 5))
    jb = jarque_bera(a)
    return {"n": len(a), "lb": lb, "jb": jb,
            "independent": not lb["structure"],
            "note": ("Trade results are autocorrelated (wins and losses come in streaks), so shuffling them "
                     "understates drawdowns; read the Monte Carlo drawdowns as a floor." if lb["structure"] else
                     "No streaks beyond chance in the trade order, so shuffling trades is fair.")}
