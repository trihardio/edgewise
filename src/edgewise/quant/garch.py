"""GARCH(1,1) and GJR-GARCH(1,1) with normal or Student-t shocks, fitted by maximum likelihood, plus what the Quant
"Models" page needs around them: standard errors, forecasts, the news impact curve, residual diagnostics, VaR with its
backtests, and a walk-forward test against EWMA (lambda 0.94) and the 21-day window.

Reused from stochastic.py (`garch_forecast`, `garch_var` as the reference recursion) and diagnostics.py
(`ljung_box`, `jarque_bera`). What stochastic.fit_garch does not do, this does: a mean, a leverage term, fat tails,
standard errors, information criteria.

Units: returns are 100 x log returns, variances are in % squared, volatilities in % per year (x sqrt(ann); ann = 252 for
stocks, forex and commodities, 365 for crypto, which trades every day). Maths in the vault: "GARCH".

Model: r[t] = mu + e[t], e[t] = sqrt(h[t]) z[t], z unit-variance (normal or standardised t),
h[t] = omega + (alpha + gamma 1[e[t-1] < 0]) e[t-1]^2 + beta h[t-1]  (gamma = 0 is plain GARCH).
Pre-sample: e^2 and h are both the exponentially weighted (0.94) mean of the first 75 e^2, as in the `arch` package.
No lookahead: h[t] uses returns up to t-1; the walk-forward refits on data before each block it forecasts.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats
from scipy.optimize import minimize
from scipy.signal import lfilter
from scipy.special import gammaln, xlogy

from edgewise.data.market import DataError
from edgewise.quant.diagnostics import jarque_bera, ljung_box
from edgewise.quant.stochastic import garch_forecast

SPECS: dict[str, tuple[str, bool, bool]] = {  # key -> (label, leverage term, Student-t shocks)
    "garch-n": ("GARCH(1,1), normal", False, False),
    "gjr-n": ("GJR-GARCH(1,1), normal", True, False),
    "garch-t": ("GARCH(1,1), Student-t", False, True),
    "gjr-t": ("GJR-GARCH(1,1), Student-t", True, True),
}
BASELINES = {"ewma": "EWMA (lambda 0.94)", "roll": "21-day window"}
HORIZONS = (1, 2, 3, 5, 10, 21, 42, 63, 126, 252)  # days ahead in the term structure
LAMBDA, WINDOW = 0.94, 21
MIN_BARS = 500
BURN = 100  # first bars skipped when scoring: the baselines and the GARCH start-up need a warm-up
SPLIT, STEP = 0.6, 63  # walk-forward: fit on the first 60%, refit every 63 bars (about a quarter), expanding window
KEEP = 1000  # bars sent to the charts
NEAR_UNIT = 0.995  # above this persistence the long-run level and half-life are not meaningful (alpha + beta is at the unit-root limit)


# ── the likelihood ───────────────────────────────────────────

def _backcast(e: np.ndarray) -> float:
    w = LAMBDA ** np.arange(min(75, len(e)))
    return float(w @ (e[: len(w)] ** 2) / w.sum())


def variance(e: np.ndarray, omega: float, alpha: float, beta: float, gamma: float = 0.0) -> np.ndarray:
    """h[i] = the variance of bar i, known at the close of bar i-1. One value longer than `e`: the last is tomorrow's."""
    b = _backcast(e)
    x = np.empty(len(e) + 1)
    x[0] = omega + (alpha + gamma / 2) * b
    x[1:] = omega + (alpha + gamma * (e < 0)) * e * e
    return lfilter([1.0], [1.0, -beta], x, zi=[beta * b])[0]


def _split(x: np.ndarray, gjr: bool, t: bool) -> tuple[float, float, float, float, float, float]:
    return x[0], x[1], x[2], x[3], (x[4] if gjr else 0.0), (x[-1] if t else 0.0)


def _nll(x: np.ndarray, r: np.ndarray, gjr: bool, t: bool) -> float:
    mu, om, al, be, ga, nu = _split(x, gjr, t)
    e = r - mu
    with np.errstate(all="ignore"):
        h = variance(e, om, al, be, ga)[:-1]
        if not np.all(np.isfinite(h)) or h.min() <= 0:
            return 1e10
        z2, n = e * e / h, len(r)
        if t:
            ll = n * (gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * math.log(math.pi * (nu - 2))) \
                - 0.5 * np.log(h).sum() - (nu + 1) / 2 * np.log1p(z2 / (nu - 2)).sum()
        else:
            ll = -0.5 * (n * math.log(2 * math.pi) + np.log(h).sum() + z2.sum())
    return float(-ll) if np.isfinite(ll) else 1e10


def _hessian(f: Any, x: np.ndarray) -> np.ndarray:
    """Central-difference Hessian, step 1e-4 of each parameter (at least 1e-6)."""
    k = len(x)
    st = np.maximum(np.abs(x), 1e-2) * 1e-4
    H = np.empty((k, k))
    for i in range(k):
        for j in range(i, k):
            ei, ej = np.zeros(k), np.zeros(k)
            ei[i], ej[j] = st[i], st[j]
            H[i, j] = H[j, i] = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * st[i] * st[j])
    return H


def fit(r: np.ndarray, gjr: bool = False, t: bool = False, start: dict[str, float] | None = None) -> dict[str, Any]:
    """Maximum likelihood by SLSQP on returns scaled to unit variance (so one set of bounds suits any asset), with the
    constraints omega > 0, alpha >= 0, beta >= 0, alpha + gamma >= 0, persistence <= 0.9999. `start` (the previous fit's
    parameters) skips the multi-start. Standard errors: inverse of the numerical Hessian of -loglik (the classical
    information matrix, not the robust sandwich), none where a parameter sits on its limit."""
    r = np.asarray(r, float)
    if len(r) < MIN_BARS or not np.isfinite(r).all():
        raise DataError(f"GARCH needs at least {MIN_BARS} finite daily returns.")
    s = float(r.std())
    if s <= 0:
        raise DataError("The returns do not move: no volatility to model.")
    rs, k = r / s, 4 + gjr + t
    names = ["mu", "omega", "alpha", "beta"] + ["gamma"] * gjr + ["nu"] * t
    lo = [-5, 1e-8, 0, 0] + [-1] * gjr + [2.05] * t
    hi = [5, 50, 1, 1] + [1.5] * gjr + [500] * t
    cons = [{"type": "ineq", "fun": lambda x: 0.9999 - (x[2] + x[3] + (x[4] / 2 if gjr else 0))}]
    if gjr:
        cons.append({"type": "ineq", "fun": lambda x: x[2] + x[4]})
    if start:
        x0 = [start["mu"] / s, start["omega"] / s**2, start["alpha"], start["beta"], *([start["gamma"]] if gjr else []), *([start["nu"]] if t else [])]
        starts = [np.array(x0, float)]
    else:
        m = float(rs.mean())
        starts = [np.array([m, 1 - a - b - 0.025, a, b] + [0.05] * gjr + [8.0] * t) for a, b in ((0.05, 0.90), (0.10, 0.80), (0.03, 0.95))]
    f = lambda x: _nll(x, rs, gjr, t)
    best = None
    for x0 in starts:
        x0 = np.clip(x0, lo, hi)
        res = minimize(f, x0, method="SLSQP", bounds=list(zip(lo, hi, strict=True)), constraints=cons, options={"maxiter": 300, "ftol": 1e-11})
        if best is None or res.fun < best.fun:
            best = res
    x = best.x
    scale = np.array([s, s * s, 1, 1] + [1] * gjr + [1] * t)  # back to the unscaled returns
    p = dict(zip(names, (x * scale).tolist(), strict=True))
    at_bound = [nm for nm, v, a, b in zip(names, x, lo, hi, strict=True) if v - a < 1e-5 or b - v < 1e-5 or (nm == "beta" and v > 0.9998)]
    se: dict[str, float | None] = dict.fromkeys(names)
    try:
        cov = np.linalg.inv(_hessian(f, x))
        d = np.diag(cov)
        if (d > 0).all() and not at_bound:
            se = dict(zip(names, (np.sqrt(d) * scale).tolist(), strict=True))
    except np.linalg.LinAlgError:
        pass
    ll = -float(best.fun) - len(r) * math.log(s)  # the likelihood of the unscaled returns
    pers = p["alpha"] + p["beta"] + p.get("gamma", 0.0) / 2
    return {"params": p, "se": se, "loglik": ll, "aic": 2 * k - 2 * ll, "bic": k * math.log(len(r)) - 2 * ll, "n": len(r), "k": k,
            "persistence": pers, "long_run_var": p["omega"] / (1 - pers) if pers < 1 else None,
            "half_life": math.log(0.5) / math.log(pers) if 0 < pers < 1 else None,
            "converged": bool(best.success), "at_bound": at_bound}


def filtered(r: np.ndarray, p: dict[str, float]) -> tuple[np.ndarray, np.ndarray]:
    """(h, e): the variance path (one longer than r, the last value is for the next bar) and the residuals."""
    e = np.asarray(r, float) - p["mu"]
    return variance(e, p["omega"], p["alpha"], p["beta"], p.get("gamma", 0.0)), e


def simulate(n: int, p: dict[str, float], seed: int = 0, burn: int = 500) -> np.ndarray:
    """A path of returns from the model with the given parameters (nu in p = Student-t shocks, else normal)."""
    rng = np.random.default_rng(seed)
    nu = p.get("nu")
    z = rng.standard_normal(n + burn) if not nu else rng.standard_t(nu, n + burn) * math.sqrt((nu - 2) / nu)
    om, al, be, ga = p["omega"], p["alpha"], p["beta"], p.get("gamma", 0.0)
    h = om / (1 - al - be - ga / 2)
    out = np.empty(n + burn)
    for i in range(n + burn):
        e = math.sqrt(h) * z[i]
        out[i] = p["mu"] + e
        h = om + (al + (ga if e < 0 else 0.0)) * e * e + be * h
    return out[burn:]


# ── forecasts, news impact, quantiles ────────────────────────

def term_structure(p: dict[str, float], h_next: float, ann: int) -> dict[str, Any]:
    """Annualised volatility averaged over the next k bars, for each k in HORIZONS (stochastic.garch_forecast; the
    leverage term enters as gamma/2 because bad and good shocks are equally likely)."""
    pers = p["alpha"] + p["beta"] + p.get("gamma", 0.0) / 2
    lr = p["omega"] / (1 - pers)
    g = {"alpha": p["alpha"] + p.get("gamma", 0.0) / 2, "beta": p["beta"], "long_run": lr}
    return {"days": list(HORIZONS), "vol": [math.sqrt(float(garch_forecast(h_next, g, k)) * ann) for k in HORIZONS],
            "long_run_vol": math.sqrt(lr * ann)}


def news_impact(p: dict[str, float], h_bar: float, sd: float, ann: int, points: int = 41) -> dict[str, list[float]]:
    """Next bar's annualised vol as a function of today's shock, with today's variance held at `h_bar`."""
    e = np.linspace(-4 * sd, 4 * sd, points)
    h = p["omega"] + p["beta"] * h_bar + (p["alpha"] + p.get("gamma", 0.0) * (e < 0)) * e * e
    return {"shock": e.tolist(), "vol": np.sqrt(h * ann).tolist()}


def _quantile(level: float, nu: np.ndarray | float | None) -> np.ndarray | float:
    """The `level` quantile of a unit-variance shock: normal, or Student-t with nu degrees of freedom scaled to unit variance."""
    if nu is None or (np.isscalar(nu) and not nu):
        return stats.norm.ppf(level)
    nu = np.asarray(nu, float)
    return stats.t.ppf(level, nu) * np.sqrt((nu - 2) / nu)


def diagnostics(z: np.ndarray, nu: float | None, arch_params: int) -> dict[str, Any]:
    """Standardised residuals z = e / sqrt(h): Ljung-Box on z (left-over drift) and z^2 (left-over clustering; its df drops by
    the number of alpha-beta-gamma terms), Jarque-Bera against the normal, QQ points against the fitted shock."""
    pr = np.linspace(0.005, 0.995, 41)
    pr = np.unique(np.r_[0.001, 0.002, pr, 0.998, 0.999])
    return {
        "lb_z": {str(k): ljung_box(z, k) for k in (10, 20)},
        "lb_z2": {str(k): ljung_box(z * z, k, arch_params) for k in (10, 20)},
        "jb": jarque_bera(z),
        "qq": {"theory": [float(_quantile(q, nu)) for q in pr], "sample": np.quantile(z, pr).tolist()},
        "skew": float(stats.skew(z)), "excess_kurtosis": float(stats.kurtosis(z)),
    }


# ── value at risk and its backtests ──────────────────────────

def kupiec(hits: np.ndarray, p: float) -> float:
    """Kupiec's proportion-of-failures test: p-value that the breach rate equals p."""
    n, x = len(hits), int(hits.sum())
    ll = lambda q: xlogy(n - x, 1 - q) + xlogy(x, q)
    return float(stats.chi2.sf(max(0.0, -2 * (ll(p) - ll(x / n))), 1))


def christoffersen(hits: np.ndarray, p: float) -> dict[str, float]:
    """Independence (breaches do not follow breaches) and conditional coverage (right rate and independent) p-values."""
    h = hits.astype(int)
    a, b = h[:-1], h[1:]
    n00, n01, n10, n11 = (int(((a == i) & (b == j)).sum()) for i in (0, 1) for j in (0, 1))
    pi = (n01 + n11) / max(1, n00 + n01 + n10 + n11)
    pi0, pi1 = n01 / max(1, n00 + n01), n11 / max(1, n10 + n11)
    ll = lambda q0, q1: xlogy(n00, 1 - q0) + xlogy(n01, q0) + xlogy(n10, 1 - q1) + xlogy(n11, q1)
    lr_ind = max(0.0, -2 * (ll(pi, pi) - ll(pi0, pi1)))
    n, x = len(hits), int(hits.sum())
    lr_pof = max(0.0, -2 * ((xlogy(n - x, 1 - p) + xlogy(x, p)) - (xlogy(n - x, 1 - x / n) + xlogy(x, x / n))))
    return {"independence_p": float(stats.chi2.sf(lr_ind, 1)), "conditional_p": float(stats.chi2.sf(lr_pof + lr_ind, 2))}


def var_test(r: np.ndarray, mu: np.ndarray, sig: np.ndarray, nu: np.ndarray | None, level: float) -> dict[str, Any]:
    """Breaches of the one-day VaR at `level` (0.95 or 0.99): a bar whose return fell below mu + sigma q(1 - level)."""
    ok = np.isfinite(sig) & np.isfinite(r)
    line = mu + sig * _quantile(1 - level, nu)
    hits = (r < line)[ok]
    n, p = int(ok.sum()), 1 - level
    if n < 30:
        return {"n": n, "breaches": None, "expected": n * p, "kupiec_p": None, "independence_p": None, "conditional_p": None}
    return {"n": n, "breaches": int(hits.sum()), "expected": n * p, "kupiec_p": kupiec(hits, p), **christoffersen(hits, p)}


# ── baselines and the scoring ────────────────────────────────

def ewma_var(r: np.ndarray) -> np.ndarray:
    """RiskMetrics: h[i] = 0.94 h[i-1] + 0.06 r[i-1]^2 (raw squared returns, zero mean), seeded with the first 20 bars' mean square;
    one value longer than r."""
    x = np.r_[np.mean(r[:20] ** 2), (1 - LAMBDA) * r * r]
    return lfilter([1.0], [1.0, -LAMBDA], x)


def rolling_var(r: np.ndarray) -> np.ndarray:
    """Sample variance of the previous 21 returns; one value longer than r, NaN before the window fills."""
    out = np.full(len(r) + 1, np.nan)
    for i in range(WINDOW, len(r) + 1):
        out[i] = r[i - WINDOW: i].var(ddof=1)
    return out


def parkinson(high: np.ndarray, low: np.ndarray) -> np.ndarray:
    """Parkinson (1980) range variance of a bar in % squared, NaN where the range is zero or missing (a flat bar is a data
    gap in Yahoo's history, not a quiet day). It ignores the overnight gap, so it reads low for stocks."""
    with np.errstate(all="ignore"):
        v = np.log(high / low) ** 2 / (4 * math.log(2)) * 1e4
    return np.where(np.isfinite(v) & (v > 0), v, np.nan)


def qlike(f: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Patton's QLIKE: ln f + y / f. Lower is better; robust to a noisy proxy, and it punishes under-forecasts hardest."""
    return np.log(f) + y / f


def _dm(d: np.ndarray) -> float | None:
    """Diebold-Mariano p-value (two-sided, normal) that the mean loss gap is zero, Newey-West variance with 4(T/100)^(2/9) lags."""
    d = d[np.isfinite(d)]
    T = len(d)
    if T < 60:
        return None
    c, L = d - d.mean(), int(4 * (T / 100) ** (2 / 9))
    lrv = c @ c / T + 2 * sum((1 - k / (L + 1)) * (c[k:] @ c[:-k]) / T for k in range(1, L + 1))
    if lrv <= 0:
        return None
    return float(2 * stats.norm.sf(abs(d.mean() / math.sqrt(lrv / T))))


def score(forecasts: dict[str, np.ndarray], proxies: dict[str, np.ndarray], cut: int) -> dict[str, Any]:
    """QLIKE and MSE of each forecast against each variance proxy, in sample [BURN, cut) and out of sample [cut, n), over the bars
    where every forecast and the proxy exist. Diebold-Mariano p-values of the out-of-sample QLIKE against EWMA and the window."""
    n = len(next(iter(forecasts.values())))
    out: dict[str, Any] = {}
    for pn, y in proxies.items():
        ok = np.isfinite(y) & np.all([np.isfinite(f) & (f > 0) for f in forecasts.values()], axis=0)
        seg = {"is": ok & (np.arange(n) >= BURN) & (np.arange(n) < cut), "oos": ok & (np.arange(n) >= cut)}
        rows: dict[str, Any] = {}
        for m, f in forecasts.items():
            row: dict[str, Any] = {}
            for sn, mask in seg.items():
                row[sn] = {"qlike": float(qlike(f[mask], y[mask]).mean()), "mse": float(((y[mask] - f[mask]) ** 2).mean()), "n": int(mask.sum())}
            for b in BASELINES:
                row[f"dm_{b}"] = None if m == b else _dm((qlike(f, y) - qlike(forecasts[b], y))[seg["oos"]])
            rows[m] = row
        out[pn] = rows
    return out


def walk_forward(r: np.ndarray, gjr: bool, t: bool, cut: int, step: int = STEP) -> dict[str, np.ndarray]:
    """Expanding-window forecasts. At each origin o (cut, cut + step, ...) the model is fitted on r[:o] only (warm-started from the
    previous fit) and used for the next `step` bars. h[i] is the variance for bar i from returns up to i-1 and the fit made
    before bar i. Returns h over all bars: bars before `cut` are filtered with the first fit (the in-sample part), mu and nu per bar."""
    n = len(r)
    h, mu, nu = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    last = None
    for o in range(cut, n, step):
        f = fit(r[:o], gjr, t, last)
        last, end = f["params"], min(o + step, n)
        hh, _ = filtered(r[:end], last)
        lo = 0 if o == cut else o
        h[lo:end], mu[lo:end], nu[lo:end] = hh[lo:end], last["mu"], last.get("nu", np.nan)
    return {"h": h, "mu": mu, "nu": nu}


# ── data ─────────────────────────────────────────────────────

CAL_TZ = {"idx": "Asia/Jakarta", "us": "America/New_York", "crypto": "UTC", "fx": "America/New_York", "cme": "America/New_York"}
# key -> name, symbol load_ohlcv understands, calendar (picks the time zone and the 252/365 year), first bar asked for.
# EURUSD starts in 2010: Yahoo's EURUSD bars of 2008-10-08 and 2008-12-08 are wrong (whole bar near 1.49-1.50 beside 1.36 and 1.28
# neighbours: +9.6% then -9.5%, +16.0% then -14.3%); from 2010 the largest daily move is 3.1% (checked 2026-12-05).
ASSETS: dict[str, dict[str, str]] = {
    "IHSG": {"name": "IHSG (IDX Composite)", "symbol": "IDX:COMPOSITE", "cal": "idx", "start": "2005-01-01"},
    "BBCA": {"name": "BBCA (Bank Central Asia)", "symbol": "IDX:BBCA", "cal": "idx", "start": "2005-01-01"},
    "BBRI": {"name": "BBRI (Bank Rakyat Indonesia)", "symbol": "IDX:BBRI", "cal": "idx", "start": "2005-01-01"},
    "TLKM": {"name": "TLKM (Telkom Indonesia)", "symbol": "IDX:TLKM", "cal": "idx", "start": "2005-01-01"},
    "BTC": {"name": "Bitcoin (BTCUSDT)", "symbol": "BINANCE:BTCUSDT", "cal": "crypto", "start": "2017-01-01"},
    "ETH": {"name": "Ethereum (ETHUSDT)", "symbol": "BINANCE:ETHUSDT", "cal": "crypto", "start": "2017-01-01"},
    "SPX": {"name": "S&P 500", "symbol": "^GSPC", "cal": "us", "start": "2005-01-01"},
    "GOLD": {"name": "Gold (COMEX front month)", "symbol": "COMEX:GC1!", "cal": "cme", "start": "2005-01-01"},
    "EURUSD": {"name": "EUR/USD", "symbol": "FX:EURUSD", "cal": "fx", "start": "2010-01-01"},
}
for _a in ASSETS.values():
    _a["tz"] = CAL_TZ[_a["cal"]]
ann_of = lambda cal: 365 if cal == "crypto" else 252


def fetch(key: str) -> tuple[Any, str]:
    """Daily bars and the name of their source. `edgewise.data.lse.bars` reads LSE Data when a key is set and falls back to
    load_ohlcv itself (naming the source); without that module, load_ohlcv directly."""
    from edgewise.data.market import CEX, load_ohlcv

    a = ASSETS[key]
    try:
        from edgewise.data import lse
    except ImportError:
        prefix = a["symbol"].partition(":")[0].upper()
        return load_ohlcv(a["symbol"], "1d", a["start"]), (CEX[prefix].title() if prefix in CEX else "Yahoo Finance")
    return lse.bars(a["symbol"], "1d", start=a["start"])


def prepare(df: Any, tz: str, now: Any = None) -> dict[str, Any]:
    """Closed daily bars to 100 x log returns. The bar of today (in the market's own zone) is dropped: it is still forming.
    No outlier filter: a rule that dropped "a big move reversed the next day" also dropped IHSG's real -8% / +7.6% days of
    22-23 January 2008 (measured 2026-12-05), so the one known bad source stretch is avoided by the start date instead."""
    import pandas as pd

    df = df.rename(columns=str.lower)
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[(df["close"] > 0) & df["close"].notna()].sort_index()
    today = (now or pd.Timestamp.now(tz="UTC")).tz_convert(tz).date()
    df = df[df.index.date < today]
    r = 100 * np.diff(np.log(df["close"].to_numpy()))
    cols = {c: df[c].to_numpy(float)[1:] if c in df else np.full(len(r), np.nan) for c in ("high", "low")}
    # unix seconds whatever the index unit: load_ohlcv's bars come back as datetime64[s] under pandas 3, not [ns]
    t = df.index[1:].tz_convert(None).to_numpy("datetime64[s]").astype("int64")
    return {"r": r, "t": t, "high": cols["high"], "low": cols["low"],
            "last_close": float(df["close"].iloc[-1]), "last_date": str(df.index[-1].date()), "first_date": str(df.index[0].date())}


# ── the whole page's numbers ─────────────────────────────────

def _round(a: Any, d: int = 4) -> list[float]:
    return np.round(np.asarray(a, float), d).tolist()


def analyse(p: dict[str, Any], ann: int, cal: str, step: int = STEP) -> dict[str, Any]:
    """Everything the page shows, from prepared returns `p` (see `prepare`). Pure: no network."""
    r, t = p["r"], p["t"]
    n = len(r)
    cut = int(n * SPLIT)
    if cut < MIN_BARS or n - cut < 250:
        raise DataError(f"Only {n} daily returns: GARCH needs {MIN_BARS} to fit and about 250 more to test.")
    sd = float(r.std())
    # in-sample fits on the whole history: parameters, standard errors, current state, forecasts
    fits = {k: fit(r, gjr, tt) for k, (_, gjr, tt) in SPECS.items()}
    best = min(fits, key=lambda k: fits[k]["bic"])
    # walk-forward: one block of forecasts per model, plus the two baselines
    wf = {k: walk_forward(r, gjr, tt, cut, step) for k, (_, gjr, tt) in SPECS.items()}
    ew, rv = ewma_var(r), rolling_var(r)
    forecasts = {**{k: wf[k]["h"] for k in SPECS}, "ewma": ew[:n], "roll": rv[:n]}
    proxies = {"sq": r * r, "range": parkinson(p["high"], p["low"])}
    scores = score(forecasts, proxies, cut)
    keep = min(KEEP, n)
    tail = slice(n - keep, n)
    oos_tail = slice(max(cut, n - keep), n)
    real21 = np.sqrt(np.r_[np.full(WINDOW - 1, np.nan), np.convolve(r * r, np.ones(WINDOW) / WINDOW, mode="valid")] * ann)
    models: dict[str, Any] = {}
    for k, (label, gjr, tt) in SPECS.items():
        f = fits[k]
        pr = f["params"]
        h, e = filtered(r, pr)
        z = e / np.sqrt(h[:-1])
        h_next, nu = float(h[-1]), pr.get("nu")
        ts = term_structure(pr, h_next, ann)
        pers = f["persistence"]
        g = {"alpha": pr["alpha"] + pr.get("gamma", 0.0) / 2, "beta": pr["beta"], "long_run": ts["long_run_vol"] ** 2 / ann}
        rows = list(range(max(1, n - keep), n + 1, 15))
        if rows[-1] != n:
            rows.append(n)
        cols = [1, 5, 10, 21, 63, 126, 252]
        sig, mu_w, nu_w = np.sqrt(wf[k]["h"]), wf[k]["mu"], (wf[k]["nu"] if tt else None)
        seg = {"is": slice(BURN, cut), "oos": slice(cut, n)}
        loss_now = {str(int(100 * lv)): float(100 * (1 - math.exp((pr["mu"] + math.sqrt(h_next) * _quantile(1 - lv, nu)) / 100))) for lv in (0.95, 0.99)}
        models[k] = {
            "label": label, "params": pr, "se": f["se"], "loglik": f["loglik"], "aic": f["aic"], "bic": f["bic"], "k": f["k"],
            "persistence": pers, "near_unit_root": pers > NEAR_UNIT, "half_life": f["half_life"], "long_run_vol": ts["long_run_vol"], "converged": f["converged"],
            "at_bound": f["at_bound"], "h_next": h_next, "vol_now": math.sqrt(h_next * ann), "var_now": loss_now,
            "term": ts, "nic": news_impact(pr, sd * sd, sd, ann), "diag": diagnostics(z, nu, 2 + gjr),
            "vol": _round(np.sqrt(h[:-1][tail] * ann), 3),
            "var_line": {str(int(100 * lv)): _round((mu_w + sig * _quantile(1 - lv, nu_w))[oos_tail], 3) for lv in (0.95, 0.99)},
            "var_tests": {str(int(100 * lv)): {sn: var_test(r[s], mu_w[s], sig[s], None if nu_w is None else nu_w[s], lv) for sn, s in seg.items()}
                          for lv in (0.95, 0.99)},
            "surface": {"horizons": cols, "dates": [int(t[i - 1]) for i in rows],
                        "z": [[round(math.sqrt(float(garch_forecast(h[i], g, c)) * ann), 3) for c in cols] for i in rows]},
        }
    gains = {}
    for pn, rows_ in scores.items():
        g_best = min(SPECS, key=lambda m: rows_[m]["oos"]["qlike"])
        gains[pn] = {"best_garch": g_best, **{b: {"qlike_diff": rows_[g_best]["oos"]["qlike"] - rows_[b]["oos"]["qlike"], "p": rows_[g_best][f"dm_{b}"],
                                                 "mse_ratio": rows_[g_best]["oos"]["mse"] / rows_[b]["oos"]["mse"]} for b in BASELINES}}
    return {
        "ann": ann, "cal": cal, "n": n, "first_date": p["first_date"], "last_date": p["last_date"], "last_close": p["last_close"],
        "best": best, "models": models,
        "split": {"cut_date": int(t[cut]), "n_is": cut - BURN, "n_oos": n - cut, "step": step, "refits": len(range(cut, n, step)),
                  "mean_return": float(r.mean()), "daily_sd": sd},
        "dates": [int(x) for x in t[tail]], "realised": _round(real21[tail], 3), "ewma_vol": _round(np.sqrt(ew[:-1][tail] * ann), 3),
        "ewma_next": float(math.sqrt(ew[-1] * ann)), "roll_next": float(math.sqrt(rv[-1] * ann)),
        "oos_dates": [int(x) for x in t[oos_tail]], "oos_returns": _round(r[oos_tail], 3),
        "score": scores, "score_models": [*SPECS, *BASELINES], "labels": {**{k: v[0] for k, v in SPECS.items()}, **BASELINES}, "gains": gains,
    }


_cache: dict[str, tuple[float, dict[str, Any]]] = {}
_locks: dict[str, Any] = {}
TTL = 900  # daily bars: the last closed bar changes once a day; 15 minutes keeps the source calls rare


def get(key: str) -> dict[str, Any]:
    """The page's payload for one asset, cached for TTL seconds (one computation at a time per asset). DataError if it cannot be built."""
    import threading
    import time

    key = key.upper()
    if key not in ASSETS:
        raise DataError(f"Unknown asset '{key[:20]}'. Known: {', '.join(ASSETS)}.")
    lock = _locks.setdefault(key, threading.Lock())
    with lock:
        hit = _cache.get(key)
        if hit and time.monotonic() - hit[0] < TTL:
            return hit[1]
        a = ASSETS[key]
        df, source = fetch(key)
        out = analyse(prepare(df, a["tz"]), ann_of(a["cal"]), a["cal"])
        out.update({"key": key, "name": a["name"], "symbol": a["symbol"], "source": source, "tz": a["tz"]})
        _cache[key] = (time.monotonic(), out)
        return out


def forecast(key: str = "IHSG", horizon: int = 21) -> dict[str, Any]:
    """Bot tool: the GARCH volatility read for one asset (IHSG, BBCA, BBRI, TLKM, BTC, ETH, SPX, GOLD, EURUSD) from its closed daily bars:
    the model with the lowest BIC, annualised vol now, averaged over `horizon` days and in the long run, persistence, half-life,
    next-day 99% VaR, and how it scored out of sample against EWMA (a measure, not a promise: it often barely beats EWMA)."""
    d = get(key)
    m = d["models"][d["best"]]
    ts = m["term"]
    j = min(range(len(ts["days"])), key=lambda i: abs(ts["days"][i] - horizon))
    sc = d["gains"]["sq"]
    return {"asset": d["name"], "source": d["source"], "as_of": d["last_date"], "model": m["label"], "annualisation_days": d["ann"],
            "vol_now": m["vol_now"], "horizon_days": ts["days"][j], "vol_horizon": ts["vol"][j], "long_run_vol": m["long_run_vol"],
            "persistence": m["persistence"], "half_life_days": m["half_life"], "var99_next_day_pct": m["var_now"]["99"],
            "oos_vs_ewma": {"best_garch": sc["best_garch"], "qlike_diff": sc["ewma"]["qlike_diff"], "dm_p": sc["ewma"]["p"]},
            "note": "Volatility, not direction. Out of sample (walk-forward, squared-return proxy): negative qlike_diff = GARCH better than EWMA; dm_p above 0.05 = not distinguishable."}
