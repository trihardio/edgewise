"""Stochastic models fitted to real data (Quant -> Stochastic). Pure functions on arrays; only the two desk tools at the
bottom download.

Each model adds one thing the plain random walk (geometric Brownian motion: constant volatility, normal returns) lacks:
- Heston (1993): volatility is itself random, pulled back to a long-run level, and correlated with the price. Fitted to
  today's option surface, it gives the distribution of the price the options imply at every horizon (the 3D graph).
- GARCH(1,1) (Bollerslev 1986): volatility clusters. Today's variance is a mix of the long-run level, yesterday's
  variance and yesterday's squared return. Gives a volatility forecast from prices alone.
- Merton (1976) jump diffusion: on top of the usual noise, rare jumps arrive at random. Explains fat tails.
- Ornstein-Uhlenbeck (in discrete time an AR(1)): a level that is pulled back to its mean, like the VIX. Gives a half-life.

A fitted model describes what its data already contain. The option-implied distribution is risk-neutral (what prices
insure against), not a forecast of where the price will go. `*_oos` functions measure forecast error out-of-sample
against the naive alternative, with parameters fitted only on the first part of the history.
"""

from __future__ import annotations

from math import log, pi, sqrt
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize
from scipy.signal import lfilter
from scipy.special import gammaln, logsumexp, ndtr

from edgewise.data.market import DataError
from edgewise.quant.vol import implied_vol

Params = tuple[float, float, float, float, float]  # kappa, theta, sigma, rho, v0
BOUNDS = ((0.1, 1e-3, 0.05, -0.98, 1e-3), (15.0, 4.0, 10.0, 0.98, 4.0))
NAMES = ("kappa", "theta", "sigma", "rho", "v0")
HORIZONS = (7, 14, 30, 60, 90, 180, 365)  # days ahead shown in the range table


# ── Heston ───────────────────────────────────────────────────
def _simpson(n: int, h: float) -> np.ndarray:
    w = np.ones(n)
    w[1:-1:2], w[2:-1:2] = 4, 2
    return w * h / 3


def total_var(t: float, kappa: float, theta: float, sigma: float, rho: float, v0: float) -> float:
    """Expected variance summed from now to t: the variance starts at v0 and decays towards theta at speed kappa."""
    return float(theta * t + (v0 - theta) * (1 - np.exp(-kappa * t)) / kappa)


def heston_cf(u: np.ndarray, t: float, kappa: float, theta: float, sigma: float, rho: float, v0: float) -> np.ndarray:
    """E[exp(iu x)] for x = ln(price at t / forward for t). Written in the form of Albrecher, Mayer, Schoutens and
    Tistaert (2007), which stays continuous at long maturities where Heston's original form jumps branch."""
    u = np.asarray(u, complex)
    b = kappa - rho * sigma * 1j * u
    d = np.sqrt(b * b + sigma**2 * (1j * u + u * u))
    g = (b - d) / (b + d)
    e = np.exp(-d * t)
    c = kappa * theta / sigma**2 * ((b - d) * t - 2 * np.log((1 - g * e) / (1 - g)))
    return np.exp(c + (b - d) / sigma**2 * (1 - e) / (1 - g * e) * v0)


def heston_call(k: np.ndarray, t: float, p: Params, z_max: float = 60.0, n: int = 2001) -> np.ndarray:
    """Call price / forward, undiscounted, at log-moneyness k = ln(strike / forward): Lewis (2001), one integral.
    The integrand has a narrow peak at u = 0 (the 1 / (u^2 + 1/4) factor, half a unit wide) and a tail that reaches
    z_max model standard deviations, hundreds of units for a one-week option. A grid uniform in y with u = sinh(y) / 4
    is dense at the peak and sparse in the tail, so one grid serves 5 days and 5 years (checked against Black-Scholes
    and against the density integral in tests/test_quant_stochastic.py)."""
    k = np.atleast_1d(np.asarray(k, float))
    y = np.linspace(0.0, np.arcsinh(4 * z_max / sqrt(total_var(t, *p))), n)
    u = np.sinh(y) / 4
    phi = heston_cf(u - 0.5j, t, *p) / (u * u + 0.25) * np.cosh(y) / 4  # du = cosh(y) / 4 dy
    integral = (np.exp(-1j * np.outer(k, u)) * phi).real @ _simpson(n, y[1] - y[0])
    return 1 - np.exp(k / 2) / pi * integral


def heston_density(x: np.ndarray, t: float, p: Params, z_max: float = 120.0, n: int = 3001) -> np.ndarray:
    """Probability density of x = ln(price at t / forward), by Fourier inversion of the characteristic function."""
    x = np.atleast_1d(np.asarray(x, float))
    u = np.linspace(0.0, z_max / sqrt(total_var(t, *p)), n)
    f = (np.exp(-1j * np.outer(x, u)) * heston_cf(u, t, *p)).real @ _simpson(n, u[1] - u[0]) / pi
    return np.maximum(f, 0.0)  # the truncated integral ripples a hair below zero in the far tails


def _black(k: np.ndarray, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Black call / forward and its slope against total volatility s = vol x sqrt(t)."""
    d1 = -k / s + s / 2
    return ndtr(d1) - np.exp(k) * ndtr(d1 - s), np.exp(-d1 * d1 / 2) / sqrt(2 * pi)


def heston_iv(k: np.ndarray, t: float, p: Params) -> np.ndarray:
    """The model's implied volatility (a fraction) at each log-moneyness, from the out-of-the-money option."""
    k = np.atleast_1d(np.asarray(k, float))
    call = k >= 0
    price = heston_call(k, t, p) - np.where(call, 0.0, 1 - np.exp(k))  # put by parity below the forward
    return implied_vol(price, 1.0, np.exp(k), t, 1.0, call)


def smiles(surface: dict[str, Any]) -> list[tuple[float, np.ndarray, np.ndarray]]:
    """(years, log-moneyness to the forward, implied vol as a fraction) per expiry of a `vol.surface` payload."""
    spot, m = float(surface["spot"]), np.asarray(surface["moneyness"], float)
    out = []
    for r in surface["expiries"]:
        ok = np.array([v is not None for v in r["iv"]])
        if ok.sum() < 3:
            continue
        t = float(r.get("t") or max(r["dte"], 1) / 365)
        iv = np.array([v for v in r["iv"] if v is not None], float) / 100
        out.append((t, np.log(m[ok] * spot / float(r.get("fwd") or spot)), iv))
    return out


def calibrate(pts: list[tuple[float, np.ndarray, np.ndarray]]) -> tuple[Params, float]:
    """Least-squares fit of the five parameters to every quoted point. Returns (parameters, RMSE in vol points).
    The residual is price error / vega, which is the implied-volatility error to first order and needs no inversion
    inside the loop. Three starting points, best kept: the surface of this problem has flat valleys (kappa against theta)."""
    if sum(len(k) for _, k, _ in pts) < 12 or len(pts) < 2:
        raise DataError("Too few option quotes to fit Heston (needs 2 expiries and 12 points).")
    mkt = []
    for t, k, iv in pts:
        c, slope = _black(k, iv * sqrt(t))
        mkt.append((t, k, c, np.maximum(slope, 0.05 / sqrt(2 * pi)) * sqrt(t)))  # floor: far wings must not dominate

    def resid(x: np.ndarray) -> np.ndarray:
        r = np.concatenate([(heston_call(k, t, tuple(x)) - c) / vega for t, k, c, vega in mkt])
        return np.nan_to_num(r, nan=10.0, posinf=10.0, neginf=-10.0)

    atm = [float(np.interp(0.0, k, iv)) for _, k, iv in pts]
    v0, theta = atm[0] ** 2, atm[-1] ** 2
    lo, hi = np.array(BOUNDS[0]), np.array(BOUNDS[1])
    best = None
    for start in ((2.0, theta, 1.0, -0.5, v0), (5.0, theta, 2.0, 0.0, v0), (0.8, theta, 0.5, -0.7, v0)):
        fit = least_squares(resid, np.clip(start, lo * 1.01, hi * 0.99), bounds=(lo, hi), max_nfev=150)
        if best is None or fit.cost < best.cost:
            best = fit
    p = tuple(float(v) for v in best.x)
    return p, float(np.sqrt(np.mean(best.fun**2)) * 100)  # type: ignore[return-value]


def _cdf(t: float, p: Params) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(x grid, density, cumulative probability) of x = ln(price / forward) at t, on 10 model standard deviations each
    way. The cumulative sum is divided by its total, which the caller can read as a check (it should be ~1)."""
    s = sqrt(total_var(t, *p))
    x = np.linspace(-10 * s, 10 * s, 1201)
    f = heston_density(x, t, p)
    c = np.concatenate([[0.0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(x))])
    return x, f, c / c[-1]


def heston(surface: dict[str, Any], rows: int = 24, cols: int = 61) -> dict[str, Any]:
    """Fit Heston to an option surface and describe what it implies: parameters, quality of fit, the density of the
    price by horizon (the 3D graph) and the ranges and tail odds read from it."""
    pts = smiles(surface)
    p, _ = calibrate(pts)
    kappa, theta, sigma, rho, v0 = p
    spot = float(surface["spot"])

    by, err, flat = [], [], []
    for (t, k, iv), r in zip(pts, [r for r in surface["expiries"] if sum(v is not None for v in r["iv"]) >= 3], strict=True):
        e = (heston_iv(k, t, p) - iv) * 100
        e = e[np.isfinite(e)]
        err.append(e)
        flat.append((iv - iv.mean()) * 100)  # the yardstick: one volatility per expiry, no smile (Black-Scholes)
        by.append({"dte": r["dte"], "rmse": float(np.sqrt(np.mean(e**2))) if len(e) else None})
    rmse = float(np.sqrt(np.mean(np.concatenate(err) ** 2)))
    flat_rmse = float(np.sqrt(np.mean(np.concatenate(flat) ** 2)))

    # forward for any horizon: the listed forwards' carry, linear in time, held flat outside the listed range
    ts = np.array([float(r.get("t") or max(r["dte"], 1) / 365) for r in surface["expiries"]])
    carry = np.array([log(float(r.get("fwd") or spot) / spot) for r in surface["expiries"]])
    fwd_ratio = lambda t: float(np.exp(np.interp(t, ts, carry / ts) * t))

    last = min(float(ts.max()), 1.0)
    days = sorted({round(d) for d in np.linspace(7, last * 365, rows)})
    x, _, c = _cdf(last, p)
    fr = fwd_ratio(last)
    lo, hi = (float(np.exp(np.interp(q, c, x)) * fr) for q in (0.05, 0.95))  # the far tails would flatten the picture
    grid = np.round(np.linspace(lo * 0.85, hi * 1.15, cols), 4)
    z = []
    for d in days:
        t = d / 365
        xs, f, _ = _cdf(t, p)
        fr = fwd_ratio(t)
        dens = np.interp(np.log(grid / fr), xs, f, left=0.0, right=0.0) / grid  # density of the price ratio
        z.append([round(float(v), 4) for v in dens])  # x 0.01 x 100: percent chance per 1% of spot

    cone = []
    for d in (h for h in HORIZONS if h <= last * 365 + 1):
        t = d / 365
        xs, _, c = _cdf(t, p)
        fr = fwd_ratio(t)
        q = {f"p{int(v * 100)}": float(np.exp(np.interp(v, c, xs)) * fr * spot) for v in (0.05, 0.25, 0.5, 0.75, 0.95)}
        atm = float(heston_iv(np.array([0.0]), t, p)[0]) * sqrt(t)  # same at-the-money volatility, no skew, no fat tails
        odds = {}
        for name, level in (("down10", 0.9), ("up10", 1.1)):
            k = log(level / fr)
            below, flat_below = float(np.interp(k, xs, c)), float(ndtr(k / atm + atm / 2))
            odds[name] = (below if level < 1 else 1 - below) * 100
            odds[f"{name}_flat"] = (flat_below if level < 1 else 1 - flat_below) * 100
        cone.append({"days": d, **q, **odds, "atm_iv": atm / sqrt(t) * 100})

    return {
        "key": surface["key"], "name": surface["name"], "spot": spot, "source": surface["source"],
        "fetched": surface["fetched"], "live": surface.get("live", True),
        "params": {"kappa": kappa, "theta": theta, "sigma": sigma, "rho": rho, "v0": v0},
        "vol_now": sqrt(v0) * 100, "vol_long": sqrt(theta) * 100, "half_life_days": log(2) / kappa * 365,
        "feller": bool(2 * kappa * theta >= sigma**2),
        # a parameter resting on its limit says the model is straining (usually at the short expiries: it has no jumps)
        "at_limit": [n for n, v, a, b in zip(NAMES, p, *BOUNDS, strict=True) if v < a * 1.02 or v > b * 0.98],
        "fit": {"rmse": rmse, "flat_rmse": flat_rmse, "points": int(sum(len(e) for e in err)), "by_expiry": by},
        "density": {"days": days, "moneyness": grid.tolist(), "z": z},
        "cone": cone,
    }


# ── GARCH(1,1) ───────────────────────────────────────────────
def garch_var(r: np.ndarray, omega: float, alpha: float, beta: float, v0: float) -> np.ndarray:
    """h[i] = the variance expected for bar i, known at the close of bar i - 1 (h[0] = v0). One value longer than `r`:
    the last one is for the bar that has not happened yet."""
    x = np.empty(len(r) + 1)
    x[0], x[1:] = v0, omega + alpha * r * r
    return lfilter([1.0], [1.0, -beta], x)


def fit_garch(r: np.ndarray) -> dict[str, float]:
    """Maximum likelihood with normal shocks on demeaned returns. `long_run` is the variance the forecast decays to."""
    r = np.asarray(r, float)
    r = r - r.mean()
    var = float(r.var())
    if len(r) < 500 or var <= 0:
        raise DataError("GARCH needs at least 500 daily returns.")

    def nll(q: np.ndarray) -> float:
        a, b, m = q
        if a + b >= 0.9995:
            return 1e12
        h = garch_var(r, m * var * (1 - a - b), a, b, var)[:-1]
        return float(0.5 * np.sum(np.log(h) + r * r / h))

    fits = [minimize(nll, s, method="L-BFGS-B", bounds=[(1e-3, 0.4), (0.3, 0.998), (0.2, 5.0)])
            for s in ((0.08, 0.90, 1.0), (0.15, 0.80, 1.0), (0.04, 0.95, 1.0))]
    a, b, m = min(fits, key=lambda f: f.fun).x
    return {"omega": float(m * var * (1 - a - b)), "alpha": float(a), "beta": float(b), "long_run": float(m * var),
            "start": var}


def garch_forecast(h_next: float | np.ndarray, g: dict[str, float], n: int) -> float | np.ndarray:
    """Average variance per bar over the next n bars, given the variance of the first of them."""
    p = g["alpha"] + g["beta"]
    return g["long_run"] + (h_next - g["long_run"]) * (1 - p**n) / (n * (1 - p))


def garch_oos(r: np.ndarray, ann: int, n: int = 21, split: float = 0.7, implied: np.ndarray | None = None) -> dict[str, Any]:
    """Forecast error over the last 30% of the history, parameters fitted on the first 70% only. Every n bars (windows
    do not overlap) three forecasts of the next n bars' realised volatility are compared: GARCH, 'the last n bars
    repeat', and the implied index when one is given (annualised %, aligned with r, value at the close before)."""
    r = np.asarray(r, float)
    cut = int(len(r) * split)
    x = r - r[:cut].mean()
    g = fit_garch(x[:cut])
    h = garch_var(x, g["omega"], g["alpha"], g["beta"], g["start"])
    at = np.arange(cut, len(x) - n + 1, n)  # origin i: everything through bar i - 1 is known
    vol = lambda v: np.sqrt(v * ann) * 100
    real = vol(np.array([np.mean(x[i:i + n] ** 2) for i in at]))
    rmse = lambda f: float(np.sqrt(np.mean((f - real) ** 2)))
    out = {"n": len(at), "garch": rmse(vol(garch_forecast(h[at], g, n))),
           "naive": rmse(vol(np.array([np.mean(x[i - n:i] ** 2) for i in at]))), "implied": None}
    if implied is not None:
        iv = np.asarray(implied, float)[at - 1]
        ok = np.isfinite(iv)
        if ok.sum() >= 10:
            out["implied"] = float(np.sqrt(np.mean((iv[ok] - real[ok]) ** 2)))
    return out


# ── Merton jump diffusion ────────────────────────────────────
def _jump_mix(lam: float, n_max: int = 6) -> tuple[np.ndarray, np.ndarray]:
    n = np.arange(n_max + 1)
    return n, -lam + n * np.log(lam) - gammaln(n + 1)  # Poisson weights, in logs


def jump_loglik(x: np.ndarray, mu: float, sig: float, lam: float, mj: float, sj: float) -> float:
    """Daily returns as a normal day plus a Poisson number of normal jumps (mean mj, standard deviation sj)."""
    n, lw = _jump_mix(lam)
    var = sig**2 + n * sj**2
    return float(np.sum(logsumexp(lw - 0.5 * np.log(2 * pi * var) - (x[:, None] - mu - n * mj) ** 2 / (2 * var), axis=1)))


def fit_jumps(r: np.ndarray) -> dict[str, float]:
    """Maximum likelihood. A jump must be at least 1.5 daily standard deviations wide, or 'jumps' would only be a
    second name for ordinary days and the likelihood could run off to a spike."""
    r = np.asarray(r, float)
    if len(r) < 500:
        raise DataError("The jump model needs at least 500 daily returns.")
    m, s = float(r.mean()), float(r.std())
    bounds = [(m - s, m + s), (0.2 * s, 1.2 * s), (1e-3, 0.5), (-8 * s, 8 * s), (1.5 * s, 12 * s)]
    fits = [minimize(lambda q: -jump_loglik(r, *q), start, method="L-BFGS-B", bounds=bounds)
            for start in ((m, 0.7 * s, 0.05, -0.5 * s, 3 * s), (m, 0.8 * s, 0.02, -1.5 * s, 4 * s), (m, 0.5 * s, 0.2, 0.0, 2 * s))]
    best = min(fits, key=lambda f: f.fun)
    mu, sig, lam, mj, sj = (float(v) for v in best.x)
    normal = float(np.sum(-0.5 * np.log(2 * pi * s * s) - (r - m) ** 2 / (2 * s * s)))
    return {"mu": mu, "sig": sig, "lam": lam, "mj": mj, "sj": sj, "loglik": float(-best.fun), "loglik_normal": normal}


def jump_tail(j: dict[str, float], centre: float, width: float) -> float:
    """Probability, under the fitted jump model, of a day further than `width` from `centre`."""
    n, lw = _jump_mix(j["lam"])
    mean, sd = j["mu"] + n * j["mj"], np.sqrt(j["sig"] ** 2 + n * j["sj"] ** 2)
    return float(np.sum(np.exp(lw) * (ndtr((centre - width - mean) / sd) + 1 - ndtr((centre + width - mean) / sd))))


# ── Ornstein-Uhlenbeck (AR(1)) ───────────────────────────────
def fit_ou(x: np.ndarray) -> dict[str, float]:
    """x[t+1] = a + b x[t] + noise by least squares. b below 1 means reversion; half-life = ln(0.5) / ln(b) bars."""
    x = np.asarray(x, float)
    if len(x) < 250:
        raise DataError("Mean reversion needs at least 250 daily values.")
    b, a = np.polyfit(x[:-1], x[1:], 1)
    if not 0 < b < 1 or log(0.5) / log(b) > len(x) / 2:  # a half-life longer than half the history is a trend, not a pull
        raise DataError("This series does not revert to a mean on this history.")
    e = float(np.std(x[1:] - (a + b * x[:-1]), ddof=2))
    return {"b": float(b), "mean": float(a / (1 - b)), "noise": e, "half_life": log(0.5) / log(b)}


def ou_forecast(x0: float | np.ndarray, o: dict[str, float], h: int | np.ndarray) -> tuple[Any, Any]:
    """(expected value, standard deviation) h bars ahead."""
    b = o["b"]
    return o["mean"] + (x0 - o["mean"]) * b**h, o["noise"] * np.sqrt((1 - b ** (2 * h)) / (1 - b * b))


def ou_oos(x: np.ndarray, n: int = 21, split: float = 0.7) -> dict[str, Any]:
    """Out-of-sample error n bars ahead, in the units of exp(x): the fitted pull to the mean against 'it stays where
    it is'. Parameters from the first 70%; forecasts every n bars over the rest."""
    x = np.asarray(x, float)
    cut = int(len(x) * split)
    o = fit_ou(x[:cut])
    at = np.arange(cut, len(x) - n, n)
    real = np.exp(x[at + n])
    rmse = lambda f: float(np.sqrt(np.mean((f - real) ** 2)))
    return {"n": len(at), "ou": rmse(np.exp(ou_forecast(x[at], o, n)[0])), "stay": rmse(np.exp(x[at]))}


# ── payloads for the API ─────────────────────────────────────
def _pts(s: pd.Series, n: int = 504) -> list[list[float]]:
    s = s.dropna().iloc[-n:]
    return [[int(pd.Timestamp(t).timestamp()), round(float(v), 3)] for t, v in s.items()]


def asset_models(close: pd.Series, implied: pd.Series | None = None, max_bars: int = 5000) -> dict[str, Any]:
    """GARCH volatility forecast and jump fit for one asset's daily closes. `implied`: an implied-volatility index in
    annualised % for the same asset (VIX for the S&P 500), to set beside the forecast."""
    close = close.dropna().iloc[-max_bars - 1:]
    r = np.log(close).diff().dropna()
    if len(r) < 750:
        raise DataError("The models need at least 750 daily returns.")
    ann = 365 if (r.index.dayofweek >= 5).mean() > 0.1 else 252  # crypto trades every day
    x = r.to_numpy()

    g = fit_garch(x)
    xc = x - x.mean()
    h = garch_var(xc, g["omega"], g["alpha"], g["beta"], g["start"])
    vol = lambda v: float(np.sqrt(v * ann) * 100)
    persistence = g["alpha"] + g["beta"]
    imp = None if implied is None else implied.reindex(r.index).ffill()
    garch = {
        "alpha": g["alpha"], "beta": g["beta"], "persistence": persistence,
        "half_life_days": log(0.5) / log(persistence), "vol_long": vol(g["long_run"]), "vol_next": vol(h[-1]),
        "term": [{"days": n, "vol": vol(garch_forecast(float(h[-1]), g, n))} for n in (1, 5, 10, 21, 42, 63)],
        "realised_21": vol(float(np.mean(xc[-21:] ** 2))),
        "implied": None if imp is None or pd.isna(imp.iloc[-1]) else float(imp.iloc[-1]),
        "series": {"garch": _pts(pd.Series(np.sqrt(h[:-1] * ann) * 100, r.index)),
                   "realised": _pts(np.sqrt((pd.Series(xc, r.index) ** 2).rolling(21).mean() * ann) * 100)},
        "oos": garch_oos(x, ann, implied=None if imp is None else imp.to_numpy()),
    }

    j = fit_jumps(x)
    m, s = float(x.mean()), float(x.std())
    jump_var = j["lam"] * (j["mj"] ** 2 + j["sj"] ** 2)
    tails = [{"sd": k, "move": k * s * 100, "seen": float((np.abs(x - m) > k * s).mean()) * ann,
              "jump": jump_tail(j, m, k * s) * ann, "normal": float(2 * ndtr(-k)) * ann} for k in (2, 3, 4, 5)]
    jumps = {
        "per_year": j["lam"] * ann, "mean": j["mj"] * 100, "sd": j["sj"] * 100, "vol_diffusive": vol(j["sig"] ** 2),
        "share_of_variance": jump_var / (j["sig"] ** 2 + jump_var) * 100,
        "aic_gain": 2 * (j["loglik"] - j["loglik_normal"]) - 2 * 3,  # 3 more parameters than the normal
        "tails": tails, "worst": float(x.min() * 100), "worst_date": r.index[int(np.argmin(x))].date().isoformat(),
    }
    return {"n": len(x), "since": r.index[0].date().isoformat(), "asof": r.index[-1].date().isoformat(), "ann": ann,
            "sigma_daily": s * 100, "garch": garch, "jumps": jumps}


def mean_reversion(level: pd.Series, ahead: int = 63) -> dict[str, Any]:
    """OU fit on the log of a positive level (a volatility index), its forecast path and the out-of-sample check."""
    level = level.dropna()
    level = level[level > 0]
    x = np.log(level.to_numpy())
    o = fit_ou(x)
    hs = np.arange(1, ahead + 1)
    mid, sd = ou_forecast(x[-1], o, hs)
    days = pd.bdate_range(level.index[-1], periods=ahead + 1)[1:]
    path = lambda v: [[int(t.timestamp()), round(float(y), 3)] for t, y in zip(days, np.exp(v), strict=True)]
    stat_sd = o["noise"] / sqrt(1 - o["b"] ** 2)
    return {
        "since": level.index[0].date().isoformat(), "asof": level.index[-1].date().isoformat(), "n": len(x),
        "last": float(level.iloc[-1]), "mean": float(np.exp(o["mean"])), "half_life_days": o["half_life"],
        "z": float((x[-1] - o["mean"]) / stat_sd), "in_21": float(np.exp(mid[20])),
        "series": _pts(level), "forecast": {"mid": path(mid), "lo": path(mid - 1.2816 * sd), "hi": path(mid + 1.2816 * sd)},
        "oos": ou_oos(x),
    }


# ── desk tools (config/tools.yaml): the only functions here that download ────
def option_implied(asset: str = "BTC") -> dict[str, Any]:
    """What today's option quotes imply for BTC, ETH or NDX: Heston parameters, fit error, and by horizon the 5-95%
    price range and the odds of a 10% drop or rise. Risk-neutral: a map of priced risk for stops and size, not a view."""
    from edgewise.quant import vol

    h = heston(vol.surface(asset))
    return {k: v for k, v in h.items() if k != "density"}


def vol_outlook(asset: str = "ES") -> dict[str, Any]:
    """GARCH volatility forecast (1 to 63 sessions) with its out-of-sample error against 'the last 21 sessions repeat',
    and the jump fit (how often and how large the stormy days are) for one Quant asset key (ES, NQ, BTC, XAU, IHSG...)."""
    from edgewise.quant import data

    name, yahoo = data.asset(asset)
    m = asset_models(data.closes(yahoo))
    del m["garch"]["series"]
    return {"key": asset.upper(), "name": name, **m}
