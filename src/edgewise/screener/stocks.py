"""Stock screener tables (Screener → IDX / US): LQ45 or the S&P 500 plus the watchlist (free data only).

Sources, in order (2026-11-25, Rassam: "make it pull data realtime, and get alternatives not just from Yahoo"):
1. A year of daily bars from Yahoo Finance, one batched download, reused for `refresh_s.stocks_daily` seconds.
2. Today's session from Yahoo's 1-minute bars, fetched on every rebuild (`refresh_s.stocks`, 60 s): it replaces or
   adds the newest daily bar, so price, change, gap and volume move during the session. Yahoo delays Jakarta quotes
   by about 10 minutes (help.yahoo.com SLN2310); no free source is real-time for IDX (that needs a paid IDX feed).
3. IDX only: the exchange's own daily summary (www.idx.id, what the IDX Brief uses) fills the newest session's close
   for any stock Yahoo has not posted yet, and when Yahoo's daily download fails the table is built from the Brief's
   cached official bars (`data/cache/brief/idx_official.parquet`) instead of failing.
No open interest or funding (stocks have neither).

Columns: chg_1d / chg_5d / chg_1m = last close against 1 / 5 / 21 sessions back; gap = today's open against the
previous close; rvol = today's volume against the 20 sessions before; vlt = ATR(14) as % of the last price;
from_high = last price against the 52-week high (Yahoo prices are dividend-adjusted, so old highs read low);
yz_vol = Yang-Zhang volatility of the last 20 daily bars, annualised % (242 sessions a year for IDX, 252 for US).
"""

from __future__ import annotations

import logging
import math
import time
from datetime import UTC, datetime
from typing import Any

import pandas as pd
import yaml

from edgewise.data.heatmap import ROOT, load_universe
from edgewise.screener import Lazy
from edgewise.ta.indicators import atr
from edgewise.ta.volatility import yang_zhang

MARKETS = ("idx", "us")


def _cfg(name: str) -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / f"{name}.yaml").read_text(encoding="utf-8")) or {}


def universe(market: str) -> list[dict[str, str]]:
    """Index constituents plus watchlist tickers (bare tickers only; a VENUE:TICKER entry keeps its venue)."""
    rows, _ = load_universe("lq45" if market == "idx" else "sp500")
    out = {r["symbol"]: r["name"] for r in rows}
    for t in (_cfg("markets").get("watchlists") or {}).get(market) or []:
        out.setdefault(str(t).rpartition(":")[2], "")
    return [{"ticker": t, "name": n} for t, n in out.items()]


def yf_symbol(market: str, ticker: str) -> str:
    return f"{ticker}.JK" if market == "idx" else ticker.replace(".", "-")  # Yahoo: BBCA.JK, BRK-B


def fetch(yf_symbols: list[str]) -> pd.DataFrame:
    import yfinance as yf

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)  # it logs every delisted ticker
    return yf.download(yf_symbols, period="1y", interval="1d", group_by="ticker", auto_adjust=True,
                       progress=False, threads=True)


def fetch_live(yf_symbols: list[str]) -> pd.DataFrame:
    """The last two sessions in 1-minute bars, one batched download. Two, because before the open "1d" is empty and
    the last session's close is exactly what Yahoo's daily bars are often missing then."""
    import yfinance as yf

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    return yf.download(yf_symbols, period="2d", interval="1m", group_by="ticker", auto_adjust=False,
                       progress=False, threads=True)


def session_bar(minutes: pd.DataFrame, tz: str) -> dict[str, Any] | None:
    """The last session in `minutes` (1-minute bars) as one daily bar, stamped like Yahoo's daily index (the date)."""
    m = minutes.rename(columns=str.lower)
    if "close" not in m.columns:
        return None
    m = m.dropna(subset=["close"])
    if m.empty:
        return None
    local = m.index.tz_convert(tz) if m.index.tz is not None else m.index
    day = local[-1].date()
    m = m[[d == day for d in local.date]]
    return {"date": pd.Timestamp(day), "open": float(m["open"].iloc[0]), "high": float(m["high"].max()),
            "low": float(m["low"].min()), "close": float(m["close"].iloc[-1]), "volume": float(m["volume"].fillna(0).sum()),
            "at": m.index[-1]}


def with_bar(bars: pd.DataFrame, bar: dict[str, Any]) -> pd.DataFrame:
    """`bars` (daily, Yahoo columns) with `bar` as the newest session: replaces that date's row or appends it."""
    out = bars.rename(columns=str.lower).copy()
    idx = out.index.tz_localize(None) if getattr(out.index, "tz", None) is not None else out.index
    out.index = pd.DatetimeIndex(idx).normalize()
    row = {k: bar[k] for k in ("open", "high", "low", "close", "volume")}
    if len(out) and out.index[-1] > bar["date"]:
        return out  # the daily bars are already past this session
    out.loc[bar["date"], list(row)] = list(row.values())
    return out.sort_index()


_official_days: dict[str, dict[str, dict[str, Any]]] = {}  # 'YYYY-MM-DD' -> {ticker: official summary row}


def official_day(day: pd.Timestamp) -> dict[str, dict[str, Any]]:
    """The exchange's summary for one IDX session by ticker (cached; empty before that session's close is out)."""
    key = str(pd.Timestamp(day).date())
    if key not in _official_days:
        from edgewise.brief.data import _official
        rows = {str(r.get("StockCode")): r for r in _official("GetStockSummary", pd.Timestamp(day)) if r.get("Close")}
        if not rows:
            return {}  # not published yet: ask again next time
        _official_days[key] = rows
    return _official_days[key]


def official_history(tickers: list[str], sessions: int = 260) -> dict[str, pd.DataFrame]:
    """Fallback daily bars from the IDX Brief's cached official summaries (raw prices, not adjusted for dividends)."""
    from edgewise.brief.data import CACHE
    path = CACHE / "idx_official.parquet"
    if not path.exists():
        return {}
    df = pd.read_parquet(path, columns=["date", "code", "prev", "open", "high", "low", "close", "volume"])
    df = df[df["code"].isin(tickers)].sort_values("date")
    out = {}
    for t, g in df.groupby("code"):
        g = g.tail(sessions).set_index("date")
        g["open"] = g["open"].where(g["open"] > 0, g["prev"])  # no opening trade: the reference price (D-043)
        out[str(t)] = g[["open", "high", "low", "close", "volume"]].astype(float)
    return out


def _pct(a: float, b: float) -> float | None:
    return 100 * (a / b - 1) if b and math.isfinite(a) and math.isfinite(b) else None


def row(market: str, ticker: str, name: str, bars: pd.DataFrame) -> dict[str, Any] | None:
    raw = bars.rename(columns=str.lower)
    df = raw.dropna(subset=["close"])
    if len(df) < 2:
        return None
    # Yahoo sometimes sends the newest session with volume but no prices: keep the last real close, flag the gap
    pending = raw.index[-1] if raw.index[-1] > df.index[-1] and (raw["volume"].iloc[-1] or 0) > 0 else None
    c, v = df["close"], df["volume"].fillna(0)
    last, prev = float(c.iloc[-1]), float(c.iloc[-2])
    avg20 = float(v.iloc[-21:-1].mean()) if len(v) > 2 else 0.0
    a = float(atr(df, 14).iloc[-1]) if len(df) > 14 else float("nan")
    yz = float(yang_zhang(df, 20, 242 if market == "idx" else 252).iloc[-1]) if len(df) > 20 else float("nan")
    hi = float(df["high"].iloc[-252:].max())
    vol = float(v.iloc[-1])
    return {
        "symbol": f"{'IDX' if market == 'idx' else 'US'}:{ticker}", "ticker": ticker, "name": name,
        "t": df.index[-1], "pending": pending, "last": last,
        "chg_1d": _pct(last, prev),
        "chg_5d": _pct(last, float(c.iloc[-6])) if len(c) > 5 else None,
        "chg_1m": _pct(last, float(c.iloc[-22])) if len(c) > 21 else None,
        "gap": _pct(float(df["open"].iloc[-1]), prev),
        "volume": vol, "lots": vol / 100 if market == "idx" else None,  # IDX lot = 100 shares
        "value": vol * last, "rvol": vol / avg20 if avg20 else None,
        "vlt": 100 * a / last if math.isfinite(a) and last else None,
        "yz_vol": yz if math.isfinite(yz) else None,
        "from_high": _pct(last, hi),
        "spark": [float(f"{x:.6g}") for x in c.iloc[-30:]],
    }


_daily: dict[str, tuple[float, dict[str, pd.DataFrame], str]] = {}  # market -> (monotonic time, bars by ticker, source)


def daily_bars(market: str, yf_of: dict[str, str]) -> tuple[dict[str, pd.DataFrame], str]:
    """A year of daily bars per ticker, reused for `refresh_s.stocks_daily` seconds. IDX falls back to the cached
    official summaries when Yahoo sends nothing."""
    ttl = float((_cfg("screener").get("refresh_s") or {}).get("stocks_daily", 300))
    hit = _daily.get(market)
    if hit and time.monotonic() - hit[0] < ttl:
        return dict(hit[1]), hit[2]
    got: dict[str, pd.DataFrame] = {}
    todo = dict(yf_of)
    for _attempt in range(2):  # Yahoo's batch drops a few tickers at random (BBCA on 2026-11-24): retry those once
        df = fetch(list(todo.values()))
        for t, sym in list(todo.items()):
            try:
                bars = df[sym] if isinstance(df.columns, pd.MultiIndex) else df
            except KeyError:
                continue
            low = bars.rename(columns=str.lower)
            if "close" in low.columns and len(low.dropna(subset=["close"])) >= 2:
                got[t] = bars
                del todo[t]
        if not todo or len(todo) > 50:
            break
    source = "daily bars from Yahoo Finance"
    if not got and market == "idx":
        got = official_history(list(yf_of))
        source = "daily bars from the exchange's own summaries (cached by the IDX Brief; Yahoo sent none)"
    if not got:
        raise RuntimeError("Yahoo Finance returned no daily bars for this market, and there is no cached fallback.")
    _daily[market] = (time.monotonic(), got, source)
    return dict(got), source


def build(market: str) -> dict[str, Any]:
    names = {u["ticker"]: u["name"] for u in universe(market)}
    yf_of = {t: yf_symbol(market, t) for t in names}
    bars_by, daily_source = daily_bars(market, yf_of)
    sources, live_at = [daily_source], None
    tz = "Asia/Jakarta" if market == "idx" else "America/New_York"
    try:  # the live layer: today's session from 1-minute bars
        live = fetch_live([yf_of[t] for t in bars_by])
        n = 0
        for t in list(bars_by):
            try:
                minutes = live[yf_of[t]] if isinstance(live.columns, pd.MultiIndex) else live
            except KeyError:
                continue
            if bar := session_bar(minutes, tz):
                bars_by[t] = with_bar(bars_by[t], bar)
                live_at = bar["at"] if live_at is None else max(live_at, bar["at"])
                n += 1
        if n:
            sources.append(f"today's prices from Yahoo 1-minute bars for {n} stocks (about 10 minutes delayed)")
    except Exception as e:  # noqa: BLE001 - the daily table still stands without the live layer
        logging.getLogger(__name__).warning("live 1-minute prices failed for %s: %s", market, e)
        sources.append("live 1-minute prices failed this round")
    rows = {t: r for t, b in bars_by.items() if (r := row(market, t, names[t], b))}
    if not rows:
        raise RuntimeError("No stock had two daily bars to compare.")
    newest = max(max(r["t"], r["pending"] or r["t"]) for r in rows.values())
    behind = [t for t, r in rows.items() if r["t"] < newest]
    if market == "idx" and behind:  # Yahoo has not posted that session's close: take the exchange's own
        try:
            day = official_day(pd.Timestamp(newest))
        except Exception as e:  # noqa: BLE001 - keep Yahoo's last close and say so
            logging.getLogger(__name__).warning("IDX official summary failed: %s", e)
            day = {}
        filled = 0
        for t in behind:
            o = day.get(t)
            if not o:
                continue
            bar = {"date": pd.Timestamp(pd.Timestamp(newest).date()), "open": float(o.get("OpenPrice") or o.get("Previous") or 0),
                   "high": float(o["High"]), "low": float(o["Low"]), "close": float(o["Close"]), "volume": float(o.get("Volume") or 0)}
            if r := row(market, t, names[t], with_bar(bars_by[t], bar)):
                rows[t] = r
                filled += 1
        if filled:
            sources.append(f"the {pd.Timestamp(newest).date()} close for {filled} stocks from the exchange's daily summary (Yahoo had not posted it)")
        behind = [t for t, r in rows.items() if r["t"] < newest]
    lists = "LQ45" if market == "idx" else "S&P 500"
    return {"market": market, "source": f"{lists} + watchlist · " + " · ".join(sources),
            "universe": len(names), "missing": sorted(set(names) - set(rows)), "behind": sorted(behind),
            "session": newest, "live_at": live_at, "as_of": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "rows": list(rows.values())}


_tables = {m: Lazy(lambda m=m: build(m), float((_cfg("screener").get("refresh_s") or {}).get("stocks", 300)), name=m)
           for m in MARKETS}


def table(market: str) -> dict[str, Any]:
    return _tables[market].get()
