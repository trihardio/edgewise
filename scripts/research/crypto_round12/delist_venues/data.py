"""F3 market-data loaders for the delisting-notice test: Binance (cache + public fapi past the cache end) and the venues'
own perps (Bybit v5 linear klines, OKX history-candles). Public endpoints, plain client name, every body checked before it
is cached. Reuses the round 10 loaders and simulator (scripts/research/crypto_round10/event_shorts/lib.py), unedited.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

R10 = Path(__file__).resolve().parents[2] / "crypto_round10" / "event_shorts"
sys.path.append(str(R10))  # after this folder: round 10 also has a fetch_bodies.py
import lib

ROOT = lib.ROOT
CACHE = ROOT / "data" / "cache" / "round12_delist"
for d in ("fapi", "bybit", "okx"):
    (CACHE / d).mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Edgewise-research"}
H = pd.Timedelta(hours=1)
STATS = {"calls": 0, "refusals": []}


def _get(url: str) -> dict | list:
    last = None
    for attempt in range(5):
        STATS["calls"] += 1
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                j = json.loads(r.read())
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if e.code in (418, 429):
                time.sleep(10 * (attempt + 1))
                continue
            STATS["refusals"].append((url[:90], last))
            raise
        # refusals sent as HTTP 200: Bybit retCode != 0, OKX code not 0 (51001 = instrument missing, a real answer)
        if isinstance(j, dict) and (("retCode" in j and j["retCode"] != 0) or ("code" in j and str(j["code"]) not in ("0", "51001"))):
            last = str(j)[:150]
            if j.get("retCode") in (10006, 10018) or str(j.get("code")) in ("50011", "50013", "50061"):
                time.sleep(5 * (attempt + 1))
                continue
            STATS["refusals"].append((url[:90], last))
        return j
    raise RuntimeError(f"gave up {url[:80]} {last}")


def ms(t: pd.Timestamp) -> int:
    return int(t.timestamp() * 1000)


def _frame(rows: list[list], qv_col: int) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=["open", "high", "low", "close", "quote_volume"])
    d = pd.DataFrame({"time": pd.to_datetime([int(r[0]) for r in rows], unit="ms", utc=True),
                      "open": [float(r[1]) for r in rows], "high": [float(r[2]) for r in rows],
                      "low": [float(r[3]) for r in rows], "close": [float(r[4]) for r in rows],
                      "quote_volume": [float(r[qv_col]) for r in rows]}).drop_duplicates("time").sort_values("time")
    return d.set_index("time")


# ── Binance fapi (past the cache end, or coins the cache lacks) ──
def fapi_symbols() -> set[str]:
    f = CACHE / "fapi" / "exchangeInfo_symbols.json"
    if not f.exists():
        j = _get("https://fapi.binance.com/fapi/v1/exchangeInfo")
        f.write_text(json.dumps(sorted(s["symbol"] for s in j["symbols"] if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT")))
    return set(json.loads(f.read_text()))


def fapi_bars(sym: str, start: pd.Timestamp) -> pd.DataFrame:
    f = CACHE / "fapi" / f"{sym}_1h_{start:%Y%m%d%H}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    rows, cur = [], ms(start)
    while True:
        j = _get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}&interval=1h&startTime={cur}&limit=1500")
        if not isinstance(j, list) or not j:
            break
        rows += j
        cur = int(j[-1][0]) + 3_600_000
        if len(j) < 1500:
            break
        time.sleep(0.15)
    d = _frame([[r[0], r[1], r[2], r[3], r[4], r[7]] for r in rows], 5)
    d = d[d.index < pd.Timestamp.now(tz="UTC").floor("h")]  # only closed bars
    d.to_parquet(f)
    return d


def fapi_funding(sym: str, start: pd.Timestamp) -> pd.Series:
    f = CACHE / "fapi" / f"{sym}_fund_{start:%Y%m%d%H}.parquet"
    if f.exists():
        return pd.read_parquet(f)["rate"]
    rows, cur = [], ms(start)
    while True:
        j = _get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={cur}&limit=1000")
        if not isinstance(j, list) or not j:
            break
        rows += j
        cur = int(j[-1]["fundingTime"]) + 1
        if len(j) < 1000:
            break
        time.sleep(0.15)
    s = pd.Series([float(r["fundingRate"]) for r in rows], index=pd.to_datetime([int(r["fundingTime"]) for r in rows], unit="ms", utc=True), name="rate")
    s.index.name = "t"
    s.to_frame().to_parquet(f)
    return s


def binance_coin(sym: str, t_notice: pd.Timestamp) -> tuple[lib.Coin | None, str]:
    """Binance perp as a lib.Coin: cache bars < 2026-11-01, fapi from then on when the 72 h hold needs it.
    Returns (coin, data_end_note)."""
    bars, fund = lib.load_bars(sym, holdout=True), lib.load_funding(sym, holdout=True)
    end_cache = lib.BAR_END_ALL
    need_ext = bars is None or (lib.entry_hour(t_notice) + pd.Timedelta(hours=80)) >= end_cache - pd.Timedelta(days=1)
    if need_ext and sym in fapi_symbols() | set(lib.all_perps()):
        start = end_cache if bars is not None else (t_notice - pd.Timedelta(days=5)).floor("D")
        try:
            ext = fapi_bars(sym, start)
            fe = fapi_funding(sym, start)
        except Exception as e:  # noqa: BLE001  logged in STATS, the event then counts as no data
            STATS["refusals"].append((sym, repr(e)[:100]))
            ext, fe = pd.DataFrame(columns=["open", "high", "low", "close", "quote_volume"]), pd.Series(dtype=float)
        ext = ext[ext["quote_volume"] > 0]
        bars = ext if bars is None else pd.concat([bars[["open", "high", "low", "close", "quote_volume"]], ext[ext.index >= end_cache]])
        if len(fe):
            fund = fe if fund is None else pd.concat([fund, fe[fe.index >= end_cache]])
    if bars is None or bars.empty:
        return None, ""
    bars = bars[~bars.index.duplicated()].sort_index()
    if fund is not None:
        fund = fund[~fund.index.duplicated()].sort_index()
    return lib.Coin(sym, bars, fund), ""


# ── venue perps ──
def bybit_coin(sym: str, t_notice: pd.Timestamp) -> tuple[lib.Coin | None, str]:
    a, b = t_notice - pd.Timedelta(hours=32), t_notice + pd.Timedelta(hours=84)
    f = CACHE / "bybit" / f"k_{sym}_{a:%Y%m%d%H}.json"
    if f.exists():
        j = json.loads(f.read_text())
    else:
        j = _get(f"https://api.bybit.com/v5/market/kline?category=linear&symbol={sym}&interval=60&start={ms(a)}&end={ms(b)}&limit=1000")
        f.write_text(json.dumps(j))
        time.sleep(0.12)
    rows = (j.get("result") or {}).get("list") or []
    bars = _frame(rows, 6)
    if bars.empty:
        return None, "venue API returned no bars"
    bars = bars[bars["quote_volume"] > 0]
    g = CACHE / "bybit" / f"f_{sym}_{a:%Y%m%d%H}.json"
    if g.exists():
        jf = json.loads(g.read_text())
    else:
        jf = _get(f"https://api.bybit.com/v5/market/funding/history?category=linear&symbol={sym}&startTime={ms(a)}&endTime={ms(b)}&limit=200")
        g.write_text(json.dumps(jf))
        time.sleep(0.12)
    fl = (jf.get("result") or {}).get("list") or []
    fund = pd.Series([float(x["fundingRate"]) for x in fl], index=pd.to_datetime([int(x["fundingRateTimestamp"]) for x in fl], unit="ms", utc=True)).sort_index() if fl else None
    if fund is not None:
        fund.index.name = "t"
    return lib.Coin(sym, bars, fund), ""


def okx_coin(inst: str, t_notice: pd.Timestamp) -> tuple[lib.Coin | None, str]:
    a, b = t_notice - pd.Timedelta(hours=32), t_notice + pd.Timedelta(hours=84)
    f = CACHE / "okx" / f"k_{inst}_{a:%Y%m%d%H}.json"
    if f.exists():
        rows = json.loads(f.read_text())
    else:
        rows, after = [], ms(b)
        for _ in range(3):
            j = _get(f"https://www.okx.com/api/v5/market/history-candles?instId={inst}&bar=1H&after={after}&limit=100")
            time.sleep(0.15)
            if str(j.get("code")) == "51001":
                rows = None
                break
            got = j.get("data") or []
            rows += got
            if not got or int(got[-1][0]) <= ms(a):
                break
            after = int(got[-1][0])
        f.write_text(json.dumps(rows))
    if not rows:
        return None, "venue API: instrument does not exist / no bars"
    bars = _frame([r for r in rows if str(r[8]) == "1"], 7)
    bars = bars[(bars.index >= a) & (bars["quote_volume"] > 0)]
    if bars.empty:
        return None, "venue API returned no bars"
    g = CACHE / "okx" / f"f_{inst}_{a:%Y%m%d%H}.json"
    if g.exists():
        fl = json.loads(g.read_text())
    else:
        jf = _get(f"https://www.okx.com/api/v5/public/funding-rate-history?instId={inst}&after={ms(b)}&limit=100")
        fl = jf.get("data") or []
        g.write_text(json.dumps(fl))
        time.sleep(0.15)
    fl = [x for x in fl if a <= pd.Timestamp(int(x["fundingTime"]), unit="ms", tz="UTC") <= b]
    fund = pd.Series([float(x["realizedRate"] or x["fundingRate"]) for x in fl], index=pd.to_datetime([int(x["fundingTime"]) for x in fl], unit="ms", utc=True)).sort_index() if fl else None
    if fund is not None:
        fund.index.name = "t"
    return lib.Coin(inst, bars, fund), ""
