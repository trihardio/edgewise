"""Quant -> Models -> PCA: the factor structure of a basket of daily returns.

Principal component analysis splits the covariance (or correlation) of N return series into N uncorrelated
directions, ordered by how much variance each one carries. The first direction of an equity basket is "the
market"; the first three of the US Treasury curve are level, slope and curvature (Litterman and Scheinkman, 1991).
It describes the past. It makes no forecast and claims no edge.

What this module measures, all on daily bars of closed sessions:
  - eigenvalues, explained and cumulative variance, loadings (sign fixed: the largest-magnitude loading is positive),
    and each day's scores on PC1..PC3;
  - the Marchenko-Pastur upper edge (1 + sqrt(N/T))^2 for correlation PCA: an eigenvalue of pure noise stays under it
    (Marchenko and Pastur, 1967), so a PC above it carries more than chance;
  - the rolling PC1 share (the "absorption ratio", Kritzman, Li, Page and Rigobon, 2011, with one eigenvector);
  - the same decomposition on the first and the second half of the sample, to see whether the structure holds.

Dates are aligned on the days every series has a close. Nothing is forward-filled: a missing day is dropped for every
series and counted. Returns across a dropped day span the gap for every series alike.
"""

from __future__ import annotations

import contextlib
import re
import threading
import time
from datetime import UTC, datetime, timedelta
from math import sqrt
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.instruments import MARKET_OF_PREFIX
from edgewise.data.market import CEX, US_EXCHANGES, DataError, SourceDown, load_ohlcv

YEARS = 5  # history asked for
WINDOW = 252  # rolling window of the absorption ratio, in observations (days every series traded)
STEP = 5  # the absorption ratio is returned every STEP observations
MIN_DAYS = 60  # fewer common days than this say nothing about a structure
PCS = 3  # components whose scores and loadings are returned
MEMO_TTL = 3600  # daily bars: an hour is fresh enough
METHODS = ("corr", "cov")
PREFIXES = {"IDX"} | set(US_EXCHANGES) | set(CEX) | set(MARKET_OF_PREFIX)
_SAFE = re.compile(r"^[A-Za-z0-9_]{2,12}:[A-Za-z0-9._!^=/-]{1,24}$")

# Hand-picked, not a ranking: 20 large US names across sectors; 10 majors that have traded on Binance since 2020.
US_LARGE = (
    ("NASDAQ", "AAPL"), ("NASDAQ", "MSFT"), ("NASDAQ", "NVDA"), ("NASDAQ", "AMZN"), ("NASDAQ", "GOOGL"),
    ("NASDAQ", "META"), ("NASDAQ", "TSLA"), ("NASDAQ", "COST"), ("NYSE", "BRK.B"), ("NYSE", "JPM"),
    ("NYSE", "V"), ("NYSE", "UNH"), ("NYSE", "XOM"), ("NYSE", "JNJ"), ("NYSE", "WMT"),
    ("NYSE", "PG"), ("NYSE", "HD"), ("NYSE", "KO"), ("NYSE", "CVX"), ("NYSE", "BAC"),
)
CRYPTO_MAJORS = ("BTC", "ETH", "BNB", "SOL", "XRP", "ADA", "DOGE", "TRX", "AVAX", "LINK")
# Stock indexes through ETFs (the bar loader has no index prefix); futures are the Yahoo continuous front month, so
# their returns include the jump at each roll.
CROSS = (
    ("AMEX:SPY", "US stocks (SPY)"), ("AMEX:EFA", "Developed ex-US stocks (EFA)"),
    ("AMEX:EEM", "Emerging stocks (EEM)"), ("IDX:COMPOSITE", "IHSG"),
    ("COMEX:GC1!", "Gold"), ("COMEX:SI1!", "Silver"), ("NYMEX:CL1!", "WTI oil"),
    ("NASDAQ:TLT", "US 20y+ Treasuries (TLT)"), ("FX:EURUSD", "EUR/USD"), ("FX:USDJPY", "USD/JPY"),
    ("BINANCE:BTCUSDT", "Bitcoin"),
)


# ── datasets ─────────────────────────────────────────────────
def _idx_assets() -> list[tuple[str, str]]:
    from edgewise.data.heatmap import load_universe

    rows, _ = load_universe("lq45")
    return [(f"IDX:{r['symbol']}", r["symbol"]) for r in rows]


def baskets() -> dict[str, dict[str, Any]]:
    """Every dataset: label, one-line note, default method, the share of the basket's days an asset must have closed on to stay in."""
    return {
        "idx": {"label": "IDX blue chips", "method": "corr", "cover": 0.99, "assets": _idx_assets(),
                "note": "The LQ45 list in config/universe, daily log returns."},
        "us": {"label": "US large caps", "method": "corr", "cover": 0.99,
               "assets": [(f"{ex}:{t}", t.replace(".", "-")) for ex, t in US_LARGE],
               "note": "20 large US stocks across sectors, hand-picked, daily log returns."},
        "crypto": {"label": "Crypto majors", "method": "corr", "cover": 0.99,
                   "assets": [(f"BINANCE:{c}USDT", c) for c in CRYPTO_MAJORS],
                   "note": "10 majors against USDT on Binance, daily log returns."},
        "cross": {"label": "Cross-asset", "method": "corr", "cover": 0.0, "assets": list(CROSS),
                  "note": "Stocks, gold, silver, oil, Treasuries, two currencies and Bitcoin; only days all of them closed."},
        "curve": {"label": "US Treasury curve", "method": "cov", "cover": 0.0, "assets": curve_assets(),
                  "note": "Daily changes of the par yield, 3 months to 30 years, in basis points."},
    }


def curve_assets() -> list[tuple[str, str]]:
    """3 months to 30 years. The 1-month bill is out: measured 2021-26, its daily changes load 0.98 on PC2 alone
    (a bill-supply effect, 10% of the variance), so with it the second component is that bill, not the slope."""
    from edgewise.quant.rates import MATURITIES

    return [(label, label) for _, label in MATURITIES if label != "1M"]


# ── data ─────────────────────────────────────────────────────
_memo: dict[str, tuple[float, pd.Series, str]] = {}
_lock = threading.Lock()


def _day_index(idx: pd.Index) -> pd.DatetimeIndex:
    d = pd.DatetimeIndex(idx)
    if d.tz is not None:
        d = d.tz_convert("UTC").tz_localize(None)
    return d.normalize()


def _bars(symbol: str, start: str, end: str) -> tuple[pd.DataFrame, str]:
    """Daily bars and the name of their source: LSE Data when it is installed and keyed, else the free sources."""
    with contextlib.suppress(Exception):  # no module, no key, or a symbol LSE cannot serve: the free source answers
        from edgewise.data import lse

        if lse.available():
            df, source = lse.bars(symbol, "1d", start=start, end=end)
            if df is not None and len(df) and "close" in df:
                return df, source
    prefix = symbol.partition(":")[0].upper()
    return load_ohlcv(symbol, "1d", start, end), (prefix.title() if prefix in CEX else "Yahoo Finance")


def closes(symbol: str) -> tuple[pd.Series, str]:
    """Closed daily closes, oldest first, indexed by date, and their source. Today's unfinished bar is never in it."""
    with _lock:
        hit = _memo.get(symbol)
    if hit and time.monotonic() - hit[0] < MEMO_TTL:
        return hit[1], hit[2]
    end = datetime.now(UTC).date()  # UTC: every bar dated before it has closed on every venue
    start = end - timedelta(days=round(365.25 * YEARS))
    df, source = _bars(symbol, start.isoformat(), end.isoformat())
    s = df["close"].astype(float)
    s.index = _day_index(df.index)
    s = s[~s.index.duplicated(keep="last")].sort_index()
    s = s[(s > 0) & (s.index < pd.Timestamp(end))]  # a log return needs a positive price
    if len(s) < 2:
        raise DataError(f"No daily bars for {symbol}.")
    with _lock:
        if len(_memo) >= 200:
            _memo.pop(next(iter(_memo)))
        _memo[symbol] = (time.monotonic(), s, source)
    return s, source


def check_symbol(raw: str) -> str:
    """A TradingView-style symbol with a known venue prefix, upper-cased. ValueError when it is not one.
    The prefix list is closed on purpose: the bar loader also reads local files (`CSV:`) and synthetic data."""
    s = raw.strip().upper()
    if not _SAFE.match(s) or s.partition(":")[0] not in PREFIXES:
        raise ValueError(f"'{raw[:30]}' is not a symbol like IDX:BBRI, NASDAQ:AAPL, BINANCE:BTCUSDT or FX:EURUSD.")
    return s


def align(series: dict[str, pd.Series], min_cover: float = 0.0) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Daily log returns, in percent, on the days every kept series has a close. No forward fill.
    An asset that traded on less than `min_cover` of the basket's days (a late listing) is left out and named."""
    union = pd.DatetimeIndex(sorted(set().union(*(s.index for s in series.values()))))
    left: list[dict[str, str]] = []
    keep: dict[str, pd.Series] = {}
    for k, s in series.items():
        cover = len(s) / max(len(union), 1)
        if cover < min_cover:
            left.append({"symbol": k, "why": f"closed on {cover:.0%} of the days, under {min_cover:.0%}"})
        elif s.nunique() < 2:
            left.append({"symbol": k, "why": "its price never changed"})
        else:
            keep[k] = s
    if len(keep) < PCS:
        raise DataError(f"Only {len(keep)} series have usable history; PCA needs at least {PCS}.")
    px = pd.concat(keep, axis=1, join="inner").sort_index()
    ret = (np.log(px).diff().dropna() * 100).replace([np.inf, -np.inf], np.nan).dropna()
    union_kept = pd.DatetimeIndex(sorted(set().union(*(s.index for s in keep.values()))))
    info = {"days_any": len(union_kept), "days_used": len(ret), "days_dropped": len(union_kept) - len(px),
            "left_out": left}
    return ret, info


def curve_changes() -> tuple[pd.DataFrame, dict[str, Any]]:
    """Daily changes of the US par yield curve in basis points. The change is taken first and rows with a hole are
    dropped after, so no change ever spans a missing maturity."""
    from edgewise.quant import rates

    raw = rates.fetch(rates.NOMINAL, years=YEARS + 1)
    cols = {src: label for src, label in rates.MATURITIES if label != "1M"}
    levels = raw[list(cols)].rename(columns=cols)
    levels = levels[levels.index >= pd.Timestamp(datetime.now(UTC).date() - timedelta(days=round(365.25 * YEARS)))]
    ch = (levels.diff() * 100).dropna()
    return ch, {"days_any": len(levels), "days_used": len(ch), "days_dropped": len(levels) - 1 - len(ch),
                "left_out": []}


# ── the maths ────────────────────────────────────────────────
def decompose(x: np.ndarray, method: str) -> dict[str, Any]:
    """PCA of a T x N matrix. `corr`: standardised columns (unit variances, eigenvalues sum to N). `cov`: centred
    columns, eigenvalues in the data's own units squared. Eigenvalues descending; each eigenvector's largest-magnitude
    entry is positive; `scores` are the first PCS components of each row."""
    if method not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    t, n = x.shape
    z = x - x.mean(axis=0)
    if method == "corr":
        z = z / z.std(axis=0, ddof=1)
    w, v = np.linalg.eigh(z.T @ z / (t - 1))
    order = np.argsort(w)[::-1]
    w, v = np.clip(w[order], 0.0, None), v[:, order]
    sign = np.sign(v[np.abs(v).argmax(axis=0), np.arange(n)])
    v = v * np.where(sign == 0, 1.0, sign)
    return {"eig": w, "vec": v, "z": z, "scores": z @ v[:, :PCS]}


def mp_edge(n: int, t: int) -> float:
    """Upper edge of the Marchenko-Pastur law for the eigenvalues of an N x N correlation matrix of T i.i.d. rows."""
    return (1 + sqrt(n / t)) ** 2


def _share(x: np.ndarray, method: str) -> float:
    with np.errstate(all="ignore"):
        mat = np.nan_to_num(np.corrcoef(x, rowvar=False) if method == "corr" else np.cov(x, rowvar=False))
    return float(np.linalg.eigvalsh(mat)[-1] / max(np.trace(mat), 1e-12))


def absorption(x: np.ndarray, method: str, window: int = WINDOW, step: int = STEP) -> list[tuple[int, float]]:
    """(row index of the window's last day, PC1 share of variance in the `window` rows ending there)."""
    ends = list(range(window, len(x) + 1, step))
    if ends and ends[-1] != len(x):
        ends.append(len(x))
    return [(e - 1, _share(x[e - window : e], method)) for e in ends]


def _sign_changes(v: np.ndarray) -> int:
    big = v[np.abs(v) >= 0.1 * np.abs(v).max()]
    return int(np.sum(np.sign(big[1:]) != np.sign(big[:-1])))


def _r(a: Any, nd: int = 4) -> Any:
    return np.round(np.asarray(a, dtype=float), nd).tolist()


def analyse(ret: pd.DataFrame, names: dict[str, str], method: str, curve: bool = False) -> dict[str, Any]:
    """Everything the page shows for one basket of returns (rows = days, columns = assets)."""
    x = ret.to_numpy(float)
    t, n = x.shape
    if t < MIN_DAYS:
        raise DataError(f"Only {t} common days; a structure needs at least {MIN_DAYS}.")
    d = decompose(x, method)
    eig, vec = d["eig"], d["vec"]
    corr_eig = eig if method == "corr" else decompose(x, "corr")["eig"]
    edge = mp_edge(n, t)
    share = eig / eig.sum()
    roll = absorption(x, method)
    out: dict[str, Any] = {
        "method": method, "n_assets": n, "n_days": t,
        "first": ret.index[0].date().isoformat(), "last": ret.index[-1].date().isoformat(),
        "assets": [{"symbol": c, "name": names.get(c, c)} for c in ret.columns],
        "eigenvalues": _r(eig, 5), "explained": _r(share, 5), "cumulative": _r(np.cumsum(share), 5),
        "loadings": _r(vec[:, :PCS], 4),
        "noise": {"edge": round(edge, 4), "edge_share": round(edge / n, 4), "above": int(np.sum(corr_eig > edge)),
                  "basis": "correlation"},
        "dates": [i.date().isoformat() for i in ret.index], "scores": _r(d["scores"], 4),
        "absorption": {"window": WINDOW, "dates": [ret.index[i].date().isoformat() for i, _ in roll],
                       "pc1": _r([s for _, s in roll], 5)},
        "ew_corr": round(float(np.corrcoef(d["scores"][:, 0], x.mean(axis=1))[0, 1]), 4),
    }
    if t >= 2 * MIN_DAYS:  # does the structure of the first half hold in the second?
        h = t // 2
        a, b = decompose(x[:h], method), decompose(x[h:], method)
        out["halves"] = {
            "split": ret.index[h].date().isoformat(),
            "pc1_first": round(float(a["eig"][0] / a["eig"].sum()), 4),
            "pc1_second": round(float(b["eig"][0] / b["eig"].sum()), 4),
            "cosine": _r([abs(float(a["vec"][:, k] @ b["vec"][:, k])) for k in range(PCS)], 4),
        }
    if curve:  # the textbook reading: no sign change = level, one = slope, two = curvature
        kinds = {0: "level", 1: "slope", 2: "curvature"}
        out["pc_names"] = [kinds.get(_sign_changes(vec[:, k])) for k in range(PCS)]
    return out


# ── entry points ─────────────────────────────────────────────
def datasets() -> list[dict[str, Any]]:
    return [{"key": k, "label": v["label"], "note": v["note"], "method": v["method"],
             "assets": [{"symbol": s, "name": nm} for s, nm in v["assets"]]} for k, v in baskets().items()]


def _gather(assets: list[tuple[str, str]], min_cover: float) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Returns of every asset on the common days. A basket (min_cover > 0) names a stock with no bars and goes on;
    a cross-asset or three-series request needs every series, so it stops. A throttled source always stops it."""
    series: dict[str, pd.Series] = {}
    sources: set[str] = set()
    missing: list[dict[str, str]] = []
    for sym, _ in assets:
        try:
            s, src = closes(sym)
        except SourceDown:
            raise
        except DataError as e:
            if min_cover == 0.0:
                raise
            missing.append({"symbol": sym, "why": str(e)[:120]})
            continue
        series[sym] = s
        sources.add(src)
    ret, info = align(series, min_cover)
    info["left_out"] += missing
    info["sources"] = sorted(sources)
    return ret, info


def run(dataset: str, method: str) -> dict[str, Any]:
    """One dataset of `baskets()`, decomposed with `method` ('corr' or 'cov')."""
    spec = baskets().get(dataset)
    if spec is None:
        raise ValueError(f"unknown dataset '{dataset[:20]}'")
    if dataset == "curve":
        ret, info = curve_changes()
        info["sources"] = ["US Treasury"]
    else:
        ret, info = _gather(spec["assets"], spec["cover"])
    out = analyse(ret, dict(spec["assets"]), method, curve=dataset == "curve")
    out.update({"dataset": dataset, "label": spec["label"], "dropped": info, "sources": info["sources"],
                "unit": "basis points" if dataset == "curve" else "% log return"})
    return out


def three(symbols: list[str], method: str) -> dict[str, Any]:
    """Any three symbols: each day is a point (r1, r2, r3) and the PC axes run through the cloud. `coords` are the
    plotted coordinates: standardised returns for `corr`, centred returns in percent for `cov`."""
    syms = [check_symbol(s) for s in symbols]
    if len(syms) != 3 or len(set(syms)) != 3:
        raise ValueError("pick three different symbols")
    ret, info = _gather([(s, s) for s in syms], 0.0)
    out = analyse(ret, {s: s for s in syms}, method)
    x = ret.to_numpy(float)
    d = decompose(x, method)
    out.update({"dataset": "three", "label": "Three series", "dropped": info, "sources": info["sources"],
                "unit": "% log return", "coords": _r(d["z"], 4)})
    return out
