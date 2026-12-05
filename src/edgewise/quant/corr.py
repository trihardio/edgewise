"""Live Pearson correlation matrix of returns across markets (Quant → Models → Correlation).

Method, in one place so the page can say it truthfully:
  * closes at the chosen bar size (1m / 5m / 15m; daily for the IDX preset), the bar still forming is dropped;
  * a grid of timestamps (session dates for daily) where at least 60% of the symbols in play have a bar, so a lone
    24-hour market cannot set the window;
  * one-bar log returns on that grid, taken only where both closes exist and, intraday, where the two grid rows are one bar
    apart. A missing bar is a missing return. Nothing is forward-filled; a closed market is never carried across its shut hours;
  * the last N such rows, Pearson r on each pair over the rows where both symbols have a return (pairwise complete),
    at least half of N, else the cell is empty.
A symbol whose last bar is older than a few bars is *stale* (its market is shut or its feed stopped). In the live view it is
left out of the matrix and the statistics. The "last session" view puts every symbol with data back in, on the latest
window where most of them traded together, and says so: that is not a live reading.
Bars: LSE Data when its key is set (src/edgewise/data/lse.py), else the free sources (Binance, Yahoo Finance).
"""

from __future__ import annotations

import logging
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError

log = logging.getLogger(__name__)

# (symbol, label, group, name). TradingView-style symbols; the order is the heat map's default order.
CROSS: list[tuple[str, str, str, str]] = [
    ("BINANCE:ADAUSDT", "ADA", "Crypto", "Cardano"), ("BINANCE:AVAXUSDT", "AVAX", "Crypto", "Avalanche"),
    ("BINANCE:BTCUSDT", "BTC", "Crypto", "Bitcoin"), ("BINANCE:SOLUSDT", "SOL", "Crypto", "Solana"),
    ("FX:AUDUSD", "AUD/USD", "Forex", "Australian dollar"), ("FX:GBPJPY", "GBP/JPY", "Forex", "Pound / yen"),
    ("FX:GBPUSD", "GBP/USD", "Forex", "Pound / dollar"), ("FX:USDCAD", "USD/CAD", "Forex", "Dollar / Canadian dollar"),
    ("FX:USDCHF", "USD/CHF", "Forex", "Dollar / Swiss franc"), ("FX:USDJPY", "USD/JPY", "Forex", "Dollar / yen"),
    ("FX:USDMXN", "USD/MXN", "Forex", "Dollar / Mexican peso"),
    ("NYMEX:NG1!", "NG", "Commodities", "Natural gas, front month"), ("NYMEX:CL1!", "WTI", "Commodities", "WTI crude, front month"),
    ("COMEX:SI1!", "Silver", "Commodities", "Silver, front month"), ("COMEX:GC1!", "Gold", "Commodities", "Gold, front month"),
    ("AMEX:DIA", "DIA", "ETFs", "Dow Jones ETF"), ("AMEX:GLD", "GLD", "ETFs", "Gold ETF"),
    ("NASDAQ:QQQ", "QQQ", "ETFs", "Nasdaq 100 ETF"), ("AMEX:SLV", "SLV", "ETFs", "Silver ETF"),
    ("AMEX:SPY", "SPY", "ETFs", "S&P 500 ETF"), ("NASDAQ:TLT", "TLT", "ETFs", "20+ year Treasury ETF"),
    ("NASDAQ:NVDA", "NVDA", "Stocks", "Nvidia"), ("NASDAQ:TSLA", "TSLA", "Stocks", "Tesla"),
    ("NASDAQ:AMD", "AMD", "Stocks", "AMD"), ("NASDAQ:AMZN", "AMZN", "Stocks", "Amazon"),
    ("NASDAQ:GOOGL", "GOOGL", "Stocks", "Alphabet"), ("NASDAQ:NFLX", "NFLX", "Stocks", "Netflix"),
    ("NASDAQ:AAPL", "AAPL", "Stocks", "Apple"), ("NASDAQ:AVGO", "AVGO", "Stocks", "Broadcom"),
    ("NYSE:XOM", "XOM", "Stocks", "Exxon Mobil"),
]
IDX: list[tuple[str, str, str, str]] = [
    ("IDX:BBCA", "BBCA", "IDX stocks", "Bank Central Asia"), ("IDX:BBRI", "BBRI", "IDX stocks", "Bank Rakyat Indonesia"),
    ("IDX:BMRI", "BMRI", "IDX stocks", "Bank Mandiri"), ("IDX:BBNI", "BBNI", "IDX stocks", "Bank Negara Indonesia"),
    ("IDX:TLKM", "TLKM", "IDX stocks", "Telkom Indonesia"), ("IDX:ASII", "ASII", "IDX stocks", "Astra International"),
    ("IDX:ADRO", "ADRO", "IDX stocks", "Alamtri Resources"), ("IDX:AMMN", "AMMN", "IDX stocks", "Amman Mineral"),
    ("IDX:ANTM", "ANTM", "IDX stocks", "Aneka Tambang"), ("IDX:UNVR", "UNVR", "IDX stocks", "Unilever Indonesia"),
    ("IDX:COMPOSITE", "IHSG", "Index", "IDX Composite"), ("FX:USDIDR", "USD/IDR", "Forex", "Dollar / rupiah"),
    ("COMEX:GC1!", "Gold", "Commodities", "Gold, front month"), ("BINANCE:BTCUSDT", "BTC", "Crypto", "Bitcoin"),
]
PRESETS = {"cross": CROSS, "idx": IDX}
TFS = {"1m": 60, "5m": 300, "15m": 900, "1d": 86400}
NS = (60, 120, 250)
MIN_SHARE = 0.6  # a grid row needs at least this share of the symbols in play
# bars kept per symbol: enough for the last session of a market that is shut for the weekend, seen from a 24-hour one
MAXBARS = {"1m": 6000, "5m": 4100, "15m": 2900, "1d": 620}
DAYS = {"1m": 5, "5m": 14, "15m": 30, "1d": 600}  # history asked of the free sources (Yahoo: 1m 7 days, 5m/15m 60)
_BARS_TTL_LIVE, _BARS_TTL_STALE, _BARS_TTL_ERR = 55.0, 300.0, 120.0


def stale_after(tf: str) -> float:
    """Seconds without a closed bar after which a symbol counts as shut or stopped."""
    return 5 * 86400.0 if tf == "1d" else max(3 * TFS[tf], 900.0)


# ── bars ───────────────────────────────────────────────────────────────────────────────────────────────────────────────

class Bars:
    """Closed-bar closes of one symbol, where they came from, and what went wrong if nothing did."""

    def __init__(self, close: pd.Series | None, source: str, error: str = "") -> None:
        self.close, self.source, self.error = close, source, error


_cache: dict[tuple[str, str], tuple[float, Bars]] = {}
_cache_lock = threading.Lock()


def _free_source(symbol: str) -> str:
    return "Binance" if symbol.startswith("BINANCE:") else "Yahoo Finance"


def _fetch(symbol: str, tf: str, start: pd.Timestamp) -> tuple[pd.DataFrame, str]:
    """Bars from `start`: LSE Data when its key is set, else Binance or Yahoo through load_ohlcv."""
    from edgewise.data import market

    s = start.strftime("%Y-%m-%dT%H:%M:%S") if symbol.startswith("BINANCE:") else start.strftime("%Y-%m-%d")
    try:
        from edgewise.data import lse  # missing until the key is set up; never required

        if lse.available():
            df, src = lse.bars(symbol, tf, start=s)
            if df is not None and len(df):
                return df, src
    except Exception as e:  # noqa: BLE001 - any LSE trouble falls back to the free source
        log.debug("LSE bars failed for %s, using the free source: %s", symbol, e)
    return market.load_ohlcv(symbol, tf, start=s), _free_source(symbol)


def _closed_close(df: pd.DataFrame, tf: str, now: pd.Timestamp) -> pd.Series:
    close = df["close"].astype(float)
    close = close[close > 0]
    if len(close) and close.index[-1] + pd.Timedelta(seconds=TFS[tf]) > now:  # the bar that is still forming
        close = close.iloc[:-1]
    return close


def get_bars(symbol: str, tf: str, now: pd.Timestamp | None = None) -> Bars:
    """Cached closes. A live symbol is refreshed after 55 s, a shut one after 5 min, a failure is retried after 2 min.
    A refresh asks only for bars since the last one and merges them in (one small request, not the whole history)."""
    now = now or pd.Timestamp.now(tz="UTC")
    key = (symbol, tf)
    with _cache_lock:
        hit = _cache.get(key)
    if hit and time.monotonic() < hit[0]:
        return hit[1]
    old = hit[1].close if hit and hit[1].close is not None and len(hit[1].close) else None
    try:
        if old is not None:
            start = old.index[-1] - pd.Timedelta(seconds=3 * TFS[tf])
            df, src = _fetch(symbol, tf, start)
            fresh = _closed_close(df, tf, now)
            close = pd.concat([old[old.index < fresh.index[0]] if len(fresh) else old, fresh])
        else:
            df, src = _fetch(symbol, tf, now - pd.Timedelta(days=DAYS[tf]))
            close = _closed_close(df, tf, now)
        close = close[~close.index.duplicated(keep="last")].sort_index().iloc[-MAXBARS[tf]:]
        if close.empty:
            raise DataError("no bars")
        bars = Bars(close, src)
        age = (now - close.index[-1]).total_seconds()
        ttl = _BARS_TTL_LIVE if age <= stale_after(tf) else _BARS_TTL_STALE
    except Exception as e:  # noqa: BLE001 - one bad symbol must not fail the rest of the matrix
        bars = Bars(old if old is not None and len(old) else None, hit[1].source if hit else _free_source(symbol), str(e)[:160])
        ttl = _BARS_TTL_ERR
    with _cache_lock:
        if len(_cache) > 400:
            _cache.clear()
        _cache[key] = (time.monotonic() + ttl, bars)
    return bars


# ── the matrix ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def crit_r(n: int, alpha: float = 0.05) -> float | None:
    """|r| above which a correlation of n pairs differs from 0 at the two-sided level alpha (t test on r)."""
    if n < 4:
        return None
    from scipy.stats import t

    tc = float(t.ppf(1 - alpha / 2, n - 2))
    return tc / math.sqrt(tc * tc + n - 2)


def _session_key(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Daily bars on the date of their own market: Yahoo stamps a day at its exchange's midnight (Jakarta, New York, London),
    which is 17:00, 05:00 or 00:00 UTC; twelve hours on lands every one of them on the right calendar date."""
    return (idx + pd.Timedelta(hours=12)).floor("D").tz_localize(None)


def returns_frame(closes: dict[str, pd.Series], tf: str, n: int) -> pd.DataFrame:
    """The last <= n rows of one-bar log returns (NaN where a symbol has none), per the rules in the module docstring."""
    if not closes:
        return pd.DataFrame()
    cols = {}
    for sym, s in closes.items():
        s = s.copy()
        if tf == "1d":
            s.index = _session_key(s.index)
            s = s[~s.index.duplicated(keep="last")]
        cols[sym] = np.log(s)
    lc = pd.DataFrame(cols).sort_index()
    lc = lc[lc.notna().mean(axis=1) >= MIN_SHARE]  # the grid: rows where enough of the symbols traded
    r = lc.diff()
    if tf != "1d" and len(lc) > 1:
        step = lc.index.to_series().diff()
        r[(step > pd.Timedelta(seconds=1.5 * TFS[tf])).to_numpy()] = np.nan  # a gap in the grid is not a one-bar return
    r = r.iloc[1:]
    r = r[r.notna().any(axis=1)]
    return r.iloc[-n:]


def pearson(r: pd.DataFrame, min_pairs: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Pairwise-complete Pearson r and the number of pairs behind each cell (cells under min_pairs are NaN)."""
    corr = r.corr(min_periods=max(3, min_pairs))
    m = r.notna().astype(float)
    return corr, (m.T @ m).astype(int)


def cluster_order(corr: pd.DataFrame) -> list[str]:
    """Rows ordered so that correlated names sit together: average-linkage on the distance sqrt((1 - r) / 2)."""
    cols = list(corr.columns)
    if len(cols) < 3:
        return cols
    from scipy.cluster.hierarchy import leaves_list, linkage
    from scipy.spatial.distance import squareform

    c = corr.fillna(0.0).to_numpy()
    c = np.clip((c + c.T) / 2, -1, 1)
    np.fill_diagonal(c, 1.0)
    d = np.sqrt(np.clip((1 - c) / 2, 0, None))
    return [cols[i] for i in leaves_list(linkage(squareform(d, checks=False), "average"))]


def _pair_stats(corr: pd.DataFrame, label: dict[str, str]) -> dict[str, Any]:
    cols = list(corr.columns)
    pairs = [(corr.iloc[i, j], cols[i], cols[j]) for i in range(len(cols)) for j in range(i + 1, len(cols))
             if np.isfinite(corr.iloc[i, j])]
    if not pairs:
        return {"mean_abs": None, "strongest": None, "inverse": None, "pairs": 0}
    hi, lo = max(pairs), min(pairs)

    def pack(p: tuple[float, str, str]) -> dict[str, Any]:
        return {"a": label[p[1]], "b": label[p[2]], "r": float(p[0])}

    return {"mean_abs": float(np.mean([abs(p[0]) for p in pairs])), "strongest": pack(hi),
            "inverse": pack(lo) if lo[0] < 0 else None,  # no negative pair: none is "inverse"
            "pairs": len(pairs)}


def build(preset: str = "cross", tf: str = "1m", n: int = 120, mode: str = "live") -> dict[str, Any]:
    """The page's payload. `mode` live: only symbols with a fresh bar. `session`: every symbol with data, on the latest window
    most of them share (not a live reading)."""
    if preset not in PRESETS:
        raise ValueError(f"unknown preset {preset}")
    if preset == "idx":
        tf = "1d"
    elif tf not in ("1m", "5m", "15m"):
        raise ValueError("window must be 1m, 5m or 15m")
    if n not in NS:
        raise ValueError(f"N must be one of {NS}")
    if mode not in ("live", "session"):
        raise ValueError("mode must be live or session")
    universe = PRESETS[preset]
    now = pd.Timestamp.now(tz="UTC")
    with ThreadPoolExecutor(max_workers=8) as pool:
        got = list(pool.map(lambda u: get_bars(u[0], tf, now), universe))
    limit = stale_after(tf)
    syms, closes = [], {}
    for (sym, label, group, name), b in zip(universe, got, strict=True):
        age = (now - b.close.index[-1]).total_seconds() if b.close is not None else None
        state = "none" if b.close is None else ("live" if age <= limit else "stale")
        syms.append({"symbol": sym, "label": label, "group": group, "name": name, "source": b.source, "state": state,
                     "last_bar": b.close.index[-1] if b.close is not None else None,
                     "age_s": round(age) if age is not None else None,
                     "last": float(b.close.iloc[-1]) if b.close is not None else None,
                     "error": b.error or None, "in_matrix": False})
        if b.close is not None and (state == "live" or mode == "session"):
            closes[sym] = b.close
    r = returns_frame(closes, tf, n)
    label = {s["symbol"]: s["label"] for s in syms}
    corr, pairs = pearson(r, n // 2) if len(r) else (pd.DataFrame(), pd.DataFrame())
    # a symbol with no valid pair at all (too few shared returns) is out of the matrix, and said so
    keep = [c for c in corr.columns if corr[c].drop(c).notna().any()] if len(corr) else []
    for s in syms:
        s["in_matrix"] = s["symbol"] in keep
        s["why_out"] = (None if s["in_matrix"] else "no data" if s["state"] == "none" else
                        "market shut or feed stopped" if s["state"] == "stale" and mode == "live" else
                        "too few shared bars at this window")
    corr, pairs = (corr.loc[keep, keep], pairs.loc[keep, keep]) if keep else (corr, pairs)
    rows = len(r)
    order = [label[c] for c in cluster_order(corr)] if keep else []
    out = {
        "preset": preset, "tf": tf, "n": n, "mode": mode, "asof": now, "refresh_s": 60,
        "symbols": syms, "keys": keep, "labels": [label[c] for c in keep],
        "matrix": corr.to_numpy().tolist() if keep else [], "pairs_n": pairs.to_numpy().tolist() if keep else [],
        "rows": rows,
        "crit_r": crit_r(rows), "stats": _pair_stats(corr, label) if keep else _pair_stats(pd.DataFrame(), label),
        "cluster_order": order,
        "live_count": sum(s["state"] == "live" for s in syms), "total": len(syms),
    }
    if tf == "1d":
        out["window"] = {"from": r.index[0].strftime("%Y-%m-%d") if rows else None,
                         "to": r.index[-1].strftime("%Y-%m-%d") if rows else None}
    else:
        out["window"] = {"from": r.index[0] if rows else None, "to": r.index[-1] if rows else None}
    return out


def matrix_tool(preset: str = "cross", tf: str = "1m", n: int = 120, mode: str = "live") -> dict[str, Any]:
    """Bot tool (config/tools.yaml quant.correlation): the statistics, the 12 most correlated and 6 most inverse pairs, and which
    symbols were left out and why. A dict every time; {"error": ...} instead of raising."""
    from edgewise.core.jsonsafe import sanitize

    try:
        d = build(preset, tf, n, mode)
    except (DataError, ValueError) as e:
        return {"error": str(e)[:300]}
    keys, m = d["labels"], d["matrix"]
    pairs = sorted(((m[i][j], keys[i], keys[j], d["pairs_n"][i][j]) for i in range(len(keys)) for j in range(i + 1, len(keys))
                    if m[i][j] is not None and np.isfinite(m[i][j])), reverse=True)

    def pack(p: tuple[float, str, str, int]) -> dict[str, Any]:
        return {"a": p[1], "b": p[2], "r": round(p[0], 3), "n": p[3]}

    return sanitize({
        "preset": d["preset"], "tf": d["tf"], "n": n, "mode": d["mode"], "asof": d["asof"], "window": d["window"], "rows": d["rows"],
        "crit_r_p05": d["crit_r"], "stats": d["stats"], "live": d["live_count"], "total": d["total"],
        "most_correlated": [pack(p) for p in pairs[:12]], "most_inverse": [pack(p) for p in pairs[::-1][:6] if p[0] < 0],
        "clusters_order": d["cluster_order"],
        "left_out": [{"symbol": s["label"], "why": s["why_out"]} for s in d["symbols"] if not s["in_matrix"]],
    })
