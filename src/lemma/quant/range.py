"""Tomorrow's high-low range forecast (HAR on the daily range, optionally with the implied-volatility index).
Vault note: "Range Forecast". Sizing from it: `lemma.portfolio.risk.range_size`.

Direction is close to unpredictable, size is not: volatility clusters (Mandelbrot 1963; Cont 2001), so today's range
says a lot about tomorrow's. Model, in logs (Corsi's 2009 HAR idea on the daily range instead of realised variance):

  ln r[t+1] = a + b1 ln r[t] + b2 ln mean(r[t-4..t]) + b3 ln mean(r[t-21..t]) (+ b4 ln(IV[t] / 100 / sqrt(252)))

r = ln(High/Low) of the daily bar, IV = the matching volatility index (VXN for the Nasdaq-100, VIX for the S&P 500,
GVZ gold, OVX oil). The forecast is the MEDIAN of tomorrow's range; the band comes from the empirical quantiles of
the model's own residuals, so it is asymmetric (a range cannot be below zero and has a fat right tail).
Everything reported is out of sample: the model is refit on data up to the origin only (expanding window, every 21
sessions) and features use bars closed at the origin. Daily bars only: this is a range model, not intraday realised
variance (Yahoo keeps no long intraday history for free).
"""

from __future__ import annotations

import threading
import time
from typing import Any

import numpy as np
import pandas as pd

from lemma.data.market import DataError
from lemma.quant.data import closes, whole_days

# key → (name, Yahoo price symbol, Yahoo implied-vol index or None, first usable date, exchange tz, local close h:m)
# NQ/ES are the whole Globex session (overnight included); NDX/SPX are the cash index, so their bar is the regular
# session only (09:30-16:00 New York). First usable date: the first year Yahoo's bars are not mostly flat (H = L).
ASSETS: dict[str, tuple[str, str, str | None, str, str, tuple[int, int]]] = {
    "NQ": ("Nasdaq 100 futures, full session", "NQ=F", "^VXN", "2001-02-01", "America/New_York", (17, 0)),
    "NDX": ("Nasdaq 100, regular session", "^NDX", "^VXN", "2001-02-01", "America/New_York", (16, 0)),
    "ES": ("S&P 500 futures, full session", "ES=F", "^VIX", "2000-10-01", "America/New_York", (17, 0)),
    "SPX": ("S&P 500, regular session", "^GSPC", "^VIX", "1990-01-02", "America/New_York", (16, 0)),
    "RTY": ("Russell 2000 futures", "RTY=F", None, "2017-08-01", "America/New_York", (17, 0)),
    "GC": ("Gold futures", "GC=F", "^GVZ", "2020-01-01", "America/New_York", (17, 0)),
    "CL": ("WTI crude futures", "CL=F", "^OVX", "2007-06-01", "America/New_York", (17, 0)),
    "IHSG": ("IDX Composite", "^JKSE", None, "1996-01-01", "Asia/Jakarta", (16, 15)),
    "BTC": ("Bitcoin", "BTC-USD", None, "2014-10-01", "UTC", (24, 0)),
}
# key → [(contract, name, dollars per 1.00 point, smallest quantity step)]; margin is broker-specific, not modelled
CONTRACTS: dict[str, list[tuple[str, str, float, float]]] = {
    "NQ": [("NQ", "E-mini Nasdaq-100", 20.0, 1), ("MNQ", "Micro Nasdaq-100", 2.0, 1)],
    "NDX": [("NQ", "E-mini Nasdaq-100", 20.0, 1), ("MNQ", "Micro Nasdaq-100", 2.0, 1)],
    "ES": [("ES", "E-mini S&P 500", 50.0, 1), ("MES", "Micro S&P 500", 5.0, 1)],
    "SPX": [("ES", "E-mini S&P 500", 50.0, 1), ("MES", "Micro S&P 500", 5.0, 1)],
    "RTY": [("RTY", "E-mini Russell 2000", 50.0, 1), ("M2K", "Micro Russell 2000", 5.0, 1)],
    "GC": [("GC", "Gold, 100 oz", 100.0, 1), ("MGC", "Micro gold, 10 oz", 10.0, 1)],
    "CL": [("CL", "Crude, 1,000 bbl", 1000.0, 1), ("MCL", "Micro crude, 100 bbl", 100.0, 1)],
    "BTC": [("BTC", "Bitcoin spot, 1 coin", 1.0, 1e-6)],
    "IHSG": [],  # an index: sized as a position value, not in contracts
}
MODELS = ("naive", "mean5", "mean22", "har", "iv", "har_iv")
COLS = {"har": ["d", "w", "m"], "iv": ["iv"], "har_iv": ["d", "w", "m", "iv"]}
LEVELS = [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95]
BAND = (0.10, 0.90)  # the 80% band
START, REFIT = 1000, 21  # first forecast after 1,000 sessions of data; refit every 21
_memo: dict[str, tuple[float, pd.DataFrame]] = {}
_lock = threading.Lock()


def ohlc(yahoo: str) -> pd.DataFrame:
    """Daily bars (Open High Low Close), oldest first, tz-naive dates; the last bar may be unfinished."""
    with _lock:
        hit = _memo.get(yahoo)
        if hit and time.monotonic() - hit[0] < 900:
            return hit[1]
    import yfinance as yf  # slow import, only needed on a cache miss

    d = yf.Ticker(yahoo).history(period="max", auto_adjust=False)[["Open", "High", "Low", "Close"]].dropna()
    if d.empty:
        raise DataError(f"Yahoo returned no daily bars for {yahoo}.")
    d = whole_days(yahoo, d)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d = d[~d.index.duplicated(keep="last")].astype(float)
    with _lock:
        _memo[yahoo] = (time.monotonic(), d)
    return d


def _finished(d: pd.DataFrame, tz: str, close: tuple[int, int], now: pd.Timestamp | None = None) -> pd.DataFrame:
    """Drop a last bar that is still trading: dated today before the close (crypto closes at 24:00, so today's bar
    always goes), or dated after today in the exchange's timezone."""
    now = now or pd.Timestamp.now(tz)
    today = now.tz_localize(None).normalize()
    last = d.index[-1]
    if last > today or (last == today and (now.hour, now.minute) < close):
        return d.iloc[:-1]
    return d


def features(d: pd.DataFrame, iv: pd.Series | None) -> pd.DataFrame:
    """Log features known at each bar's close: r (today's ln(High/Low)), d = ln r, w and m (ln of its 5- and 22-day
    means), iv (ln of the implied-vol index as a daily fraction; its last print up to 3 sessions back)."""
    r = np.log(d["High"] / d["Low"]).where(lambda x: x > 0)  # a bar with H = L carries no range information
    f = pd.DataFrame({"r": r, "d": np.log(r), "w": np.log(r.rolling(5, min_periods=3).mean()),
                      "m": np.log(r.rolling(22, min_periods=15).mean())}, index=d.index)
    if iv is not None:
        f["iv"] = np.log(iv.where(iv > 0).reindex(d.index, method="ffill", limit=3) / 100 / np.sqrt(252))
    return f.dropna()


def _fit(f: pd.DataFrame, cols: list[str], upto: int) -> tuple[np.ndarray, np.ndarray]:
    """OLS of ln r[s+1] on the features at s, for s < upto: the last target used is row `upto`, the origin itself.
    Returns coefficients and residuals."""
    X = np.column_stack([np.ones(upto), f[cols].to_numpy()[:upto]])
    y = f["d"].to_numpy()[1:upto + 1]
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return b, y - X @ b


def _nw_t(x: np.ndarray, lag: int = 5) -> float:
    """t-statistic of the mean of x with a Newey-West variance (Diebold-Mariano style)."""
    n, x0 = len(x), x - x.mean()
    v = float(x0 @ x0) / n
    for k in range(1, lag + 1):
        v += 2 * (1 - k / (lag + 1)) * float(x0[k:] @ x0[:-k]) / n
    return float(x.mean() / np.sqrt(v / n)) if v > 0 else float("nan")


def evaluate(f: pd.DataFrame, models: tuple[str, ...]) -> dict[str, Any]:
    """Out-of-sample forecast of every next-session range, the fitted models refit on past data only.
    Error = |forecast - actual| in ln(High/Low), which is the range as a fraction of price."""
    n = len(f)
    if n < START + 250:
        raise DataError(f"Only {n} usable sessions; at least {START + 250} are needed for an out-of-sample test.")
    y = f["d"].shift(-1).to_numpy()
    simple = {"naive": "d", "mean5": "w", "mean22": "m"}
    pred = {m: np.full(n, np.nan) for m in models}
    lo, hi = {m: np.full(n, np.nan) for m in models}, {m: np.full(n, np.nan) for m in models}
    for i0 in range(START, n - 1, REFIT):
        i1 = min(i0 + REFIT, n - 1)  # origins i0..i1-1 (their target, session i+1, exists)
        for m in models:
            if m in simple:
                pred[m][i0:i1] = f[simple[m]].to_numpy()[i0:i1]
                continue
            b, res = _fit(f, COLS[m], i0)
            pred[m][i0:i1] = np.column_stack([np.ones(i1 - i0), f[COLS[m]].to_numpy()[i0:i1]]) @ b
            q = np.quantile(res, BAND)
            lo[m][i0:i1], hi[m][i0:i1] = pred[m][i0:i1] + q[0], pred[m][i0:i1] + q[1]
    ok = ~np.isnan(y) & ~np.isnan(pred["naive"])
    actual = np.exp(y[ok])
    out: dict[str, Any] = {"n_oos": int(ok.sum()), "first": f.index[np.argmax(ok)].date().isoformat(), "models": {}}
    base = np.abs(np.exp(pred["naive"][ok]) - actual)
    recent = slice(-1260, None)  # last five years of out-of-sample forecasts
    for m in models:
        e = np.abs(np.exp(pred[m][ok]) - actual)
        row: dict[str, Any] = {"mae": float(e.mean()), "gain": float(1 - e.mean() / base.mean()),
                               "gain_5y": float(1 - e[recent].mean() / base[recent].mean()),
                               "t": _nw_t(base - e) if m != "naive" else None}
        if m in COLS:
            inside = (y[ok] >= lo[m][ok]) & (y[ok] <= hi[m][ok])
            row["coverage"], row["coverage_5y"] = float(inside.mean()), float(inside[recent].mean())
            row["width"] = float(np.median(np.exp(hi[m][ok]) / np.exp(lo[m][ok])))
        out["models"][m] = row
    return out


def clustering(f: pd.DataFrame, d: pd.DataFrame) -> dict[str, float]:
    """One-day dependence: today's return against tomorrow's, and today's range against tomorrow's."""
    ret = np.log(d["Close"]).diff().reindex(f.index)
    a, b = ret.iloc[:-1].to_numpy(), ret.iloc[1:].to_numpy()
    k = ~np.isnan(a) & ~np.isnan(b)
    corr = lambda x, y: float(np.corrcoef(x, y)[0, 1])
    c_ret, c_abs = corr(a[k], b[k]), corr(np.abs(a[k]), np.abs(b[k]))
    r, lr = f["r"].to_numpy(), f["d"].to_numpy()
    c_r, c_lr = corr(r[:-1], r[1:]), corr(lr[:-1], lr[1:])
    return {"ret": c_ret, "ret_r2": c_ret ** 2, "range": c_r, "range_r2": c_r ** 2, "log_range": c_lr,
            "log_range_r2": c_lr ** 2, "abs_ret": c_abs, "abs_ret_r2": c_abs ** 2}


def frac(lx: float) -> float:
    """ln(ln(High/Low)) → the range as a fraction of the low: undo both logs."""
    return float(np.expm1(np.exp(lx)))


def exceed(fc: dict[str, Any], points: float) -> float:
    """Chance that the next session's whole high-low range is wider than `points`, read off the residual quantiles
    of a `forecast`. Known only between the 5th and 95th percentile: 0.95 or 0.05 beyond them."""
    z = float(np.log(np.log1p(points / fc["close"]))) - fc["mu"]
    return float(1 - np.interp(z, fc["resid_q"], fc["levels"]))


def forecast(key: str = "NQ") -> dict[str, Any]:
    """Next session's range forecast for `key`, the model's out-of-sample record, and the inputs sizing needs.
    Points are the range fraction times the last close (tomorrow's low is not known yet)."""
    key = key.upper()
    if key not in ASSETS:
        raise DataError(f"Unknown asset '{key[:20]}'. Known: {', '.join(ASSETS)}.")
    name, yahoo, iv_sym, first, tz, close = ASSETS[key]
    d = ohlc(yahoo)
    d = d[d.index >= first]
    d = _finished(d[(d > 0).all(axis=1)], tz, close)
    iv = closes(iv_sym) if iv_sym else None
    f = features(d, iv)
    models = MODELS if iv is not None else tuple(m for m in MODELS if "iv" not in COLS.get(m, []))
    best = models[-1]
    ev = evaluate(f, models)
    cols = COLS[best]
    b, res = _fit(f, cols, len(f) - 1)  # every pair whose target is known
    mu = float(np.concatenate([[1.0], f[cols].to_numpy()[-1]]) @ b)
    qs = np.quantile(res, LEVELS)
    last_bar, last = f.index[-1], float(d["Close"].loc[f.index[-1]])
    step = pd.Timedelta(days=1)
    nxt = last_bar + step if key == "BTC" else pd.bdate_range(last_bar + step, periods=1)[0]  # exchange holidays not known
    at = lambda lx: {"pct": 100 * frac(lx), "points": last * frac(lx)}
    lo, hi = at(mu + qs[LEVELS.index(BAND[0])]), at(mu + qs[LEVELS.index(BAND[1])])
    return {
        "key": key, "name": name, "model": best, "last_bar": last_bar.date().isoformat(),
        "for_date": nxt.date().isoformat(), "close": last,
        "iv": {"symbol": iv_sym, "value": float(np.exp(f["iv"].iloc[-1]) * 100 * np.sqrt(252))} if iv is not None else None,
        "today": at(float(f["d"].iloc[-1])), "median": at(mu),
        "band80": {"low_pct": lo["pct"], "high_pct": hi["pct"], "low_points": lo["points"], "high_points": hi["points"]},
        "levels": LEVELS, "resid_q": [float(v) for v in qs], "mu": mu,
        "contracts": [{"symbol": s, "name": n, "per_point": p, "step": q} for s, n, p, q in CONTRACTS[key]],
        "oos": ev, "clustering": clustering(f, d), "sessions": len(f), "since": f.index[0].date().isoformat(),
        "coef": {c: float(v) for c, v in zip(["const", *cols], b, strict=True)},
        "source": "Yahoo daily bars" + (f" + {iv_sym}" if iv_sym else ""),
    }
