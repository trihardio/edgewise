"""Data for the IDX brief: every IDX stock's daily bars, the composite index and the outside markets, cached on disk.

Free sources only (Yahoo Finance through yfinance). idx.co.id answers scripts with HTTP 403 (checked 2026-11-24), so
there is no foreign-flow or broker-summary data here.

- universe(): the stocks Yahoo lists on the Jakarta exchange (838 on 2026-11-24). Only names listed today, so a
  backtest on it misses delisted stocks (survivorship bias); the liquidity filter is applied per day in signals.py.
- panel(): wide frames (date x ticker) of open/high/low/close/volume, split-adjusted but not dividend-adjusted
  (auto_adjust=False), so an ex-dividend drop shows as a real price drop.
- outside(): the composite (^JKSE) and outside markets as one frame of closes, each with the UTC time its bar becomes
  known. known_at() answers "what was the last close known at time T", which is how the brief avoids look-ahead:
  at the IDX close the same day's US session has not happened yet.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import ROOT, DataError

CACHE = ROOT / "data" / "cache" / "brief"
FIELDS = ("open", "high", "low", "close", "volume")
YEARS = 5
UNIVERSE_TTL = 7 * 86_400
INDEX = "^JKSE"

# Outside markets: Yahoo ticker -> (label, exchange time zone, local time the daily bar is final).
# A bar dated D is treated as known only from that local time on D. Futures settle 17:00 New York; currency bars
# run to the end of the London day. Singapore and Kuala Lumpur close after 16:15 Jakarta, so they are left out.
OUTSIDE: dict[str, tuple[str, str, str]] = {
    "^JKSE": ("IHSG", "Asia/Jakarta", "16:15"),
    "^GSPC": ("S&P 500", "America/New_York", "16:00"),
    "^IXIC": ("Nasdaq", "America/New_York", "16:00"),
    "^DJI": ("Dow Jones", "America/New_York", "16:00"),
    "^VIX": ("VIX", "America/New_York", "16:15"),
    "^TNX": ("US 10-year yield", "America/New_York", "15:00"),
    "EIDO": ("EIDO (Indonesia ETF, US-listed)", "America/New_York", "16:00"),
    "GC=F": ("Gold", "America/New_York", "17:00"),
    "SI=F": ("Silver", "America/New_York", "17:00"),
    "CL=F": ("WTI crude", "America/New_York", "17:00"),
    "HG=F": ("Copper", "America/New_York", "17:00"),
    "DX-Y.NYB": ("US dollar index", "America/New_York", "17:00"),
    "USDIDR=X": ("USD/IDR", "Europe/London", "23:59"),
    "^N225": ("Nikkei 225", "Asia/Tokyo", "15:30"),
    "^HSI": ("Hang Seng", "Asia/Hong_Kong", "16:10"),
    "000001.SS": ("Shanghai Composite", "Asia/Shanghai", "15:00"),
    # Yahoo's crypto day is the UTC calendar day: final at 00:00 UTC (07:00 Jakarta) the next day. A risk gauge that
    # trades through the IDX night; added 2026-11-25 for the outlook study (brief/outlook.py).
    "BTC-USD": ("Bitcoin (USD)", "UTC", "23:59"),
}


def _quiet() -> None:
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def universe(refresh: bool = False) -> list[dict[str, Any]]:
    """[{ticker, name, market_cap}] for every Jakarta-listed equity on Yahoo, cached a week."""
    path = CACHE / "universe.json"
    if not refresh and path.exists() and time.time() - path.stat().st_mtime < UNIVERSE_TTL:
        return json.loads(path.read_text(encoding="utf-8"))
    import yfinance as yf
    from yfinance import EquityQuery

    _quiet()
    rows: list[dict[str, Any]] = []
    while True:
        r = yf.screen(EquityQuery("eq", ["exchange", "JKT"]), offset=len(rows), size=250,
                      sortField="intradaymarketcap", sortAsc=False)
        quotes = r.get("quotes") or []
        rows += [{"ticker": q["symbol"].removesuffix(".JK"), "name": q.get("longName") or q.get("shortName") or "",
                  "market_cap": q.get("marketCap")} for q in quotes if q.get("symbol", "").endswith(".JK")]
        if not quotes or len(rows) >= (r.get("total") or 0):
            break
    if len(rows) < 500:  # the exchange lists 900+; a short answer is a failed call, never a real universe
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        raise DataError(f"Yahoo listed only {len(rows)} Jakarta stocks; refusing to use a partial universe.")
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return rows


def _download(symbols: list[str], period: str) -> dict[str, pd.DataFrame]:
    import yfinance as yf

    _quiet()
    out: dict[str, pd.DataFrame] = {}
    todo = list(symbols)
    for _attempt in range(2):  # Yahoo's batch drops a few tickers at random: ask once more for those
        for i in range(0, len(todo), 100):
            chunk = todo[i:i + 100]
            df = yf.download(chunk, period=period, interval="1d", auto_adjust=False, group_by="ticker",
                             progress=False, threads=True)
            for s in chunk:
                try:
                    one = df[s] if isinstance(df.columns, pd.MultiIndex) else df
                except KeyError:
                    continue
                one = one.rename(columns=str.lower)
                one = one[[c for c in FIELDS if c in one.columns]].dropna(how="all")
                if len(one):
                    out[s] = one
        todo = [s for s in symbols if s not in out]
        if not todo:
            break
    return out


def index_history(refresh: bool = False) -> pd.DataFrame:
    """The composite's daily bars from Yahoo's first full OHLC bar (1995; 1990-1995 are close-only), for the IHSG
    chart only: the panel and every model keep YEARS. Old bars do not change, so they are fetched once and kept
    (`refresh` asks again). Yahoo's closes match the exchange's to the cent on 2021-11 to 2026-11 (1,203 sessions)."""
    path = CACHE / "index_history.parquet"
    if path.exists() and not refresh:
        return pd.read_parquet(path)
    got = _download([INDEX], "max").get(INDEX)
    if got is None or got.empty:
        return pd.read_parquet(path) if path.exists() else pd.DataFrame(columns=list(FIELDS))
    got.index = _dates(got.index)
    got = got[~got.index.duplicated(keep="last")]
    got = got.loc[(got["high"] > got["low"]).idxmax():]
    CACHE.mkdir(parents=True, exist_ok=True)
    got.to_parquet(path)
    return got


def _dates(idx: pd.Index) -> pd.DatetimeIndex:
    """Bar dates as plain dates (Yahoo stamps daily bars at local midnight, with or without a zone)."""
    i = pd.DatetimeIndex(idx)
    return pd.DatetimeIndex((i.tz_localize(None) if i.tz is not None else i).date)


def _merge(old: pd.DataFrame | None, new: pd.DataFrame) -> pd.DataFrame:
    if old is None or old.empty:
        return new.sort_index()
    both = pd.concat([old[~old.index.isin(new.index)], new])
    return both.sort_index()


def _store(name: str, fresh: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Long frame (date, symbol, fields) merged into the parquet file `name`; newer rows replace older ones."""
    path = CACHE / f"{name}.parquet"
    if not fresh:
        return pd.read_parquet(path) if path.exists() else pd.DataFrame()
    parts = []
    for s, df in fresh.items():
        d = df.copy()
        d.index = _dates(d.index)
        d = d[~d.index.duplicated(keep="last")]
        d["symbol"] = s
        parts.append(d.set_index("symbol", append=True))
    new = pd.concat(parts) if parts else pd.DataFrame()
    new.index.names = ["date", "symbol"]
    old = pd.read_parquet(path) if path.exists() else None
    merged = _merge(old, new) if len(new) else (old if old is not None else new)
    CACHE.mkdir(parents=True, exist_ok=True)
    merged.to_parquet(path)
    return merged


def update(full: bool = False, stocks: bool = True) -> dict[str, Any]:
    """Fetch Yahoo bars: everything (5 years) the first time or with full=True, otherwise the last month, merged in.
    `stocks=False` skips the 838 stock downloads (the exchange's summaries carry them) and updates outside markets."""
    names = [f"{u['ticker']}.JK" for u in universe()] if stocks else []
    have = (CACHE / "idx_daily.parquet").exists() and (CACHE / "outside_daily.parquet").exists()
    period = f"{YEARS}y" if full or not have else "1mo"
    t0 = time.time()
    got = _download(names, period) if names else {}
    out = _download(list(OUTSIDE), period)
    a, b = _store("idx_daily", got), _store("outside_daily", out)
    return {"period": period, "stocks": len(got), "missing": sorted(set(names) - set(got))[:50],
            "outside": len(out), "rows": len(a) + len(b), "seconds": round(time.time() - t0, 1),
            "last": str(a.index.get_level_values("date").max().date()) if len(a) else None}


# ── the exchange's own daily summary ─────────────────────────────────────────────────────────────
# www.idx.id serves IDX's public site and answers a plain request (no login, no special headers) for the daily
# stock summary: official OHLC, the previous close adjusted for splits and rights, value, trade count and foreign
# buy / sell in shares, for every stock listed THAT day (so delisted names are in the past files). The endpoint is
# undocumented: one request a second, each date fetched once and kept. www.idx.co.id refuses scripts (HTTP 403).
OFFICIAL = "https://www.idx.id/primary/TradingSummary/{kind}?length=9999&start=0&date={ymd}"
STOCK_FIELDS = {"StockCode": "code", "StockName": "name", "Previous": "prev", "OpenPrice": "open", "High": "high",
                "Low": "low", "Close": "close", "Volume": "volume", "Value": "value", "Frequency": "freq",
                "ForeignBuy": "fbuy", "ForeignSell": "fsell", "NonRegularValue": "nr_value", "ListedShares": "listed",
                # best bid/offer queued at the close (raw prices, shares): the only free IDX order-book figure
                "Bid": "bid", "BidVolume": "bid_vol", "Offer": "offer", "OfferVolume": "offer_vol"}


def _official(kind: str, day: pd.Timestamp) -> list[dict[str, Any]]:
    import urllib.request

    url = OFFICIAL.format(kind=kind, ymd=day.strftime("%Y%m%d"))
    req = urllib.request.Request(url, headers={"User-Agent": "Edgewise"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r).get("data") or []


def update_official(days: list[pd.Timestamp] | None = None, pause: float = 1.0) -> dict[str, Any]:
    """Fetch the exchange's summary for each session not on disk yet (default: every session in the Yahoo panel)."""
    spath, ipath = CACHE / "idx_official.parquet", CACHE / "idx_index.parquet"
    old_s = pd.read_parquet(spath) if spath.exists() else None
    old_i = pd.read_parquet(ipath) if ipath.exists() else None
    have = set(pd.DatetimeIndex(old_s["date"].unique())) if old_s is not None else set()
    if days is None:
        days = list(pd.DatetimeIndex(_long("idx_daily").index.get_level_values("date").unique()).sort_values())
    todo = [pd.Timestamp(d) for d in days if pd.Timestamp(d) not in have]
    new_s, new_i, failed, empty = [], [], [], []

    def flush() -> None:
        nonlocal old_s, old_i, new_s, new_i
        if new_s:
            old_s = pd.concat([x for x in (old_s, pd.DataFrame(new_s)) if x is not None], ignore_index=True)
            CACHE.mkdir(parents=True, exist_ok=True)
            old_s.to_parquet(spath)
        if new_i:
            old_i = pd.concat([x for x in (old_i, pd.DataFrame(new_i)) if x is not None], ignore_index=True)
            old_i.to_parquet(ipath)
        new_s, new_i = [], []

    for n, day in enumerate(todo):
        try:
            rows = _official("GetStockSummary", day)
            idx = _official("GetIndexSummary", day) if rows else []
        except Exception as e:  # noqa: BLE001 - one bad day must not lose the days already fetched
            failed.append(f"{day.date()}: {type(e).__name__}")
            time.sleep(pause * 3)
            continue
        if not rows:
            empty.append(str(day.date()))
        for r in rows:
            new_s.append({"date": day, **{v: r.get(k) for k, v in STOCK_FIELDS.items()}})
        for r in idx:
            if r.get("IndexCode") == "COMPOSITE":
                new_i.append({"date": day, "prev": r.get("Previous"), "high": r.get("Highest"), "low": r.get("Lowest"),
                              "close": r.get("Close"), "value": r.get("Value"), "freq": r.get("Frequency")})
        if n % 40 == 39:
            flush()
        time.sleep(pause)
    flush()
    return {"asked": len(todo), "failed": failed[:20], "empty": empty[:20],
            "sessions": int(old_s["date"].nunique()) if old_s is not None else 0}


QUEUE = ("bid", "bid_vol", "offer", "offer_vol")


def update_queue(sessions: int = 20, pause: float = 1.0) -> dict[str, Any]:
    """Fill the closing best bid / offer (D-051) into the newest `sessions` stored days that lack it: one summary request
    per day, the same call the daily update makes, merged into idx_official.parquet by date and code. Days fetched after
    D-051 already carry the fields, so they are skipped. The full 5-year backfill (about 1,200 requests) is not this."""
    spath = CACHE / "idx_official.parquet"
    df = pd.read_parquet(spath)
    for c in QUEUE:
        if c not in df:
            df[c] = np.nan
    days = sorted(pd.DatetimeIndex(df["date"].unique()))[-sessions:]
    todo = [d for d in days if df.loc[df["date"] == d, "bid"].isna().all()]
    filled, failed = [], []
    for day in todo:
        try:
            rows = _official("GetStockSummary", day)
        except Exception as e:  # noqa: BLE001 - one bad day must not lose the rest
            failed.append(f"{day.date()}: {type(e).__name__}")
            continue
        got = pd.DataFrame([{"code": r.get("StockCode"), **{v: r.get(k) for k, v in STOCK_FIELDS.items() if v in QUEUE}}
                            for r in rows]).set_index("code")
        m = df["date"] == day
        for c in QUEUE:
            df.loc[m, c] = df.loc[m, "code"].map(got[c]).to_numpy(dtype=float)
        filled.append(str(day.date()))
        time.sleep(pause)
    if filled:
        tmp = spath.with_suffix(".tmp.parquet")
        df.to_parquet(tmp)
        tmp.replace(spath)  # one step: a reader never sees half a file
    return {"filled": filled, "failed": failed, "already": len(days) - len(todo)}


def update_brokers(days: list[pd.Timestamp], pause: float = 1.0) -> dict[str, Any]:
    """The exchange's market-wide broker summary for each session not on disk yet: one row per member firm with its
    traded volume, value and trade count. The file has ONE total per broker, buys and sells together (checked
    2026-11-25): which side a broker was on, and per-stock broker flow, need a broker login or a paid feed (D-051)."""
    path = CACHE / "idx_brokers.parquet"
    old = pd.read_parquet(path) if path.exists() else None
    have = set(pd.DatetimeIndex(old["date"].unique())) if old is not None else set()
    new, failed = [], []
    for day in (pd.Timestamp(d) for d in days if pd.Timestamp(d) not in have):
        try:
            rows = _official("GetBrokerSummary", day)
        except Exception as e:  # noqa: BLE001 - the brief is still built without this table
            failed.append(f"{day.date()}: {type(e).__name__}")
            continue
        new += [{"date": day, "code": r.get("IDFirm"), "name": r.get("FirmName"), "volume": r.get("Volume"),
                 "value": r.get("Value"), "freq": r.get("Frequency")} for r in rows]
        time.sleep(pause)
    if new:
        old = pd.concat([x for x in (old, pd.DataFrame(new)) if x is not None], ignore_index=True)
        CACHE.mkdir(parents=True, exist_ok=True)
        old.to_parquet(path)
    return {"sessions": int(old["date"].nunique()) if old is not None else 0, "failed": failed}


def brokers() -> pd.DataFrame | None:
    path = CACHE / "idx_brokers.parquet"
    return pd.read_parquet(path) if path.exists() else None


def _long(name: str) -> pd.DataFrame:
    path = CACHE / f"{name}.parquet"
    if not path.exists():
        raise DataError(f"No cached bars at {path}. Run `python -m edgewise brief --update` first.")
    return pd.read_parquet(path)


def official_panel(min_sessions: int = 250) -> dict[str, pd.DataFrame] | None:
    """Wide frames from the exchange's summaries, or None when fewer than `min_sessions` are on disk.

    Prices are back-adjusted for splits and rights with the exchange's own reference price: on a corporate-action
    day `prev` differs from the last close, and that ratio rescales every earlier bar. Cash dividends are not
    adjusted (the exchange does not adjust `prev` for them). Extra frames: value (rupiah), freq (trades), fbuy and
    fsell (foreign shares, raw), listed (shares listed that day), raw_close, raw_volume and adj (the factor)."""
    path = CACHE / "idx_official.parquet"
    if not path.exists():
        return None
    long = pd.read_parquet(path)
    if long["date"].nunique() < min_sessions:
        return None
    long = long.drop_duplicates(["date", "code"], keep="last")
    num = [c for c in long.columns if c not in ("date", "code", "name")]
    long[num] = long[num].apply(pd.to_numeric, errors="coerce")
    w = {f: long.pivot(index="date", columns="code", values=f) for f in num}
    for frame in w.values():
        frame.index = pd.DatetimeIndex(frame.index)
    close = w["close"].where(w["close"] > 0)
    prev = w["prev"].where(w["prev"] > 0)
    last = close.ffill().shift(1)
    factor = (prev / last).where(prev.notna() & last.notna())
    factor = factor.where((factor - 1).abs() > 1e-6, 1.0).fillna(1.0)
    adj = factor.iloc[::-1].cumprod().iloc[::-1].shift(-1).fillna(1.0)  # product of the factors AFTER each bar
    traded = (w["volume"] > 0) & (w["high"] > 0) & (w["low"] > 0)
    # The summary's OpenPrice is the pre-opening auction price: 0 when a stock had no match there, which until late
    # 2024 was every stock outside the pre-opening list (about 45 names). High and low are always given. A missing
    # open comes from Yahoo's bar, rescaled to the exchange's close (measured 2026-11-25: within half a tick of the
    # exchange's open on 99.7% of the 299,560 rows that have both). Where neither has one, `open_known` is False and
    # the open shown is the reference price held inside the day's range: fine for a chart, not for a test.
    open_ = w["open"].where(w["open"] > 0)
    ypath = CACHE / "idx_daily.parquet"
    if ypath.exists():
        y = pd.read_parquet(ypath, columns=["open", "close", "volume"])
        y = y[(y["close"] > 0) & (y["volume"] > 0)]
        est = (y["open"] / y["close"]).unstack("symbol")
        est.columns = [c.removesuffix(".JK") for c in est.columns]
        est.index = pd.DatetimeIndex(est.index)
        est = (est.reindex(index=close.index, columns=close.columns) * close).round()
        open_ = open_.where(open_.notna(), est.where((est >= w["low"]) & (est <= w["high"])))
    known = open_.notna() & traded
    open_ = open_.where(open_.notna(), prev.clip(lower=w["low"], upper=w["high"])).fillna(close)
    out = {"close": close * adj, "adj": adj, "raw_close": close, "raw_volume": w["volume"].where(close.notna()),
           "volume": (w["volume"] / adj).where(close.notna()), "open_known": known,
           "open": open_.where(traded, close) * adj}
    for f in ("high", "low"):
        out[f] = w[f].where(traded, close) * adj  # a day without trades is a flat bar at the close
    for f in ("value", "freq", "fbuy", "fsell", "nr_value", "listed"):
        out[f] = w[f].where(close.notna())
    names = long.sort_values("date").drop_duplicates("code", keep="last").set_index("code")["name"]
    out["names"] = names.to_frame("name")
    return out


def panel(source: str = "auto") -> dict[str, pd.DataFrame]:
    """{'open': date x ticker, ...} for IDX stocks. The exchange's own summaries when they are on disk
    (`source` auto or official), otherwise Yahoo's bars (ticker without .JK, rows with no close dropped)."""
    if source in ("auto", "official"):
        off = official_panel()
        yahoo = CACHE / "idx_daily.parquet"
        if off is not None and source == "auto" and yahoo.exists():
            # a backfill still running leaves the summaries ending years ago: use them only once they are current
            newest = pd.read_parquet(yahoo, columns=["close"]).index.get_level_values("date").max()
            if off["close"].index[-1] < pd.Timestamp(newest) - pd.Timedelta(days=7):
                off = None
        if off is not None:
            return off
        if source == "official":
            raise DataError("No exchange summaries on disk. Run `python -m edgewise brief --update` first.")
    long = _long("idx_daily")
    long = long[long["close"].notna()]
    wide = {f: long[f].unstack("symbol") for f in FIELDS}
    for f in FIELDS:
        wide[f].columns = [c.removesuffix(".JK") for c in wide[f].columns]
        wide[f].index = pd.DatetimeIndex(wide[f].index)
    return wide


def outside() -> pd.DataFrame:
    """Long frame of outside-market bars with `known` = the UTC time each daily bar is final."""
    long = _long("outside_daily").reset_index()
    long = long[long["close"].notna() & long["symbol"].isin(OUTSIDE)]
    known = []
    for s, part in long.groupby("symbol"):
        _, tz, hhmm = OUTSIDE[s]
        local = pd.DatetimeIndex(part["date"]) + pd.Timedelta(f"{hhmm}:00")
        known.append(pd.Series(local.tz_localize(tz, ambiguous="NaT", nonexistent="shift_forward").tz_convert("UTC"),
                               index=part.index))
    long["known"] = pd.concat(known).sort_index() if known else pd.NaT
    return long.dropna(subset=["known"]).sort_values("known").reset_index(drop=True)


def known_at(out: pd.DataFrame, symbol: str, when: pd.DatetimeIndex) -> pd.DataFrame:
    """For each UTC time in `when`: the last two closes of `symbol` final by then (close, prev, date). No look-ahead."""
    one = out[out["symbol"] == symbol][["known", "date", "close"]].copy()
    one["prev"] = one["close"].shift(1)
    left = pd.DataFrame({"when": when}).sort_values("when")
    got = pd.merge_asof(left, one, left_on="when", right_on="known", direction="backward")
    return got.set_index("when")[["close", "prev", "date", "known"]]


def decision_time(dates: pd.DatetimeIndex, hhmm: str = "16:30", plus_days: int = 0) -> pd.DatetimeIndex:
    """UTC time of `hhmm` Jakarta on each IDX date (the brief is built at 16:30, after post-trading ends 16:15)."""
    local = pd.DatetimeIndex(dates) + pd.Timedelta(days=plus_days) + pd.Timedelta(f"{hhmm}:00")
    return local.tz_localize("Asia/Jakarta").tz_convert("UTC")
