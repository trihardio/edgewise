"""Options flow and positioning: the free series that exist, and causal signal functions on them.

Vault notes: "Put-Call Ratio", "Options Flow", "Implied Volatility Skew", "VIX Term Structure", "Max Pain".
Related, not repeated here: quant/vix.py (VIX handle table, VVIX), quant/gex.py (dealer gamma by strike).

What the free data is (checked 2026-11-25), and what it is not:
- Cboe put/call volume: `cdn.cboe.com/resources/options/volume_and_call_put_ratios/{total,equity,index}pc.csv` holds
  2006-11-01 to 2019-10-04 (the file was frozen then); from 2019-10-07 on, one JSON per day at
  `cdn.cboe.com/data/us/options/market_statistics/daily/<YYYY-MM-DD>_daily_options` (volume and OPEN INTEREST by
  call/put). Both cover Cboe's own exchanges only, not the whole US market. No buyer/seller flag: a put "volume" can
  be a hedge bought or a put sold, so volume is activity, not direction (Pan and Poteshman need signed Cboe data).
- Cboe index histories (VIX, VIX3M, VVIX, SKEW) as CSV on `cdn.cboe.com/api/global/us_indices/daily_prices/`.
- Deribit public API: DVOL daily history from 2021-03-24 and a live option book summary (no history of the book).
Network code caches under data/cache/learn/optionsflow/ (git-ignored). Everything below `# signals` is pure.
"""

from __future__ import annotations

import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from math import erf, log, sqrt
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import get, get_json

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "learn" / "optionsflow"
CBOE_INDEX = "https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv"
CBOE_PC_OLD = "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/{}pc.csv"
CBOE_PC_DAY = "https://cdn.cboe.com/data/us/options/market_statistics/daily/{}_daily_options"
DERIBIT = "https://www.deribit.com/api/v2/public/"
LEGACY_END = pd.Timestamp("2019-10-04")  # last day of the frozen Cboe csv files
DAILY_START = date(2019, 10, 7)  # first day with a per-day JSON
DVOL_START_MS = 1_609_459_200_000  # 2021-01-01: DVOL history starts 2021-03-24


def _cached(name: str, ttl: float, url: str, params: dict[str, Any] | None = None) -> bytes:
    path = CACHE / name
    if path.exists() and time.time() - path.stat().st_mtime < ttl:
        return path.read_bytes()
    body = get(url, params)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return body


# fetchers ------------------------------------------------------------------------------------------------------------

def cboe_index(name: str, ttl: float = 6 * 3600) -> pd.Series:
    """Daily close of a Cboe index (VIX, VIX3M, VVIX, SKEW, VIX9D), oldest first, indexed by date."""
    if name not in {"VIX", "VIX3M", "VVIX", "SKEW", "VIX9D"}:
        raise DataError(f"Unknown Cboe index '{name[:20]}'.")
    df = pd.read_csv(io.BytesIO(_cached(f"index-{name}.csv", ttl, CBOE_INDEX.format(name))))
    col = "CLOSE" if "CLOSE" in df.columns else name
    s = pd.Series(df[col].astype(float).to_numpy(), pd.to_datetime(df["DATE"], format="%m/%d/%Y"), name=name)
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


def cboe_put_call_legacy() -> pd.DataFrame:
    """2006-11-01 to 2019-10-04 Cboe put/call volume: columns {total,equity,index}_{call,put}_vol."""
    parts = []
    for kind in ("total", "equity", "index"):
        raw = _cached(f"pc-old-{kind}.csv", 30 * 86400, CBOE_PC_OLD.format(kind)).decode("utf-8", "replace")
        df = pd.read_csv(io.StringIO(raw), skiprows=2, skipinitialspace=True)
        df.columns = [c.strip().upper() for c in df.columns]
        calls, puts = df["CALLS" if "CALLS" in df.columns else "CALL"], df["PUTS" if "PUTS" in df.columns else "PUT"]
        idx = pd.to_datetime(df["DATE"], format="%m/%d/%Y")
        parts.append(pd.DataFrame({f"{kind}_call_vol": calls.to_numpy(float), f"{kind}_put_vol": puts.to_numpy(float)},
                                  index=idx))
    return pd.concat(parts, axis=1).sort_index()


def parse_daily_options(obj: dict[str, Any]) -> dict[str, float]:
    """One day's Cboe JSON to call/put volume and open interest for all products, equity and index options."""
    out: dict[str, float] = {}
    for key, sect in (("total", "SUM OF ALL PRODUCTS"), ("equity", "EQUITY OPTIONS"), ("index", "INDEX OPTIONS")):
        rows = {r["name"]: r for r in obj[sect]}
        for what, tag in (("VOLUME", "vol"), ("OPEN INTEREST", "oi")):
            out[f"{key}_call_{tag}"] = float(rows[what]["call"])
            out[f"{key}_put_{tag}"] = float(rows[what]["put"])
    return out


def _pc_day(d: date, today: date) -> dict[str, float] | None:
    """One cached day; None when Cboe has no file (weekend, holiday) or the request failed."""
    path = CACHE / "pc" / f"{d.isoformat()}.json"
    if path.exists():
        obj = json.loads(path.read_text())
        return None if obj.get("none") else obj
    try:
        row = parse_daily_options(get_json(CBOE_PC_DAY.format(d.isoformat()), timeout=30))
    except Exception as e:  # noqa: BLE001  403 = no file for that day; anything else is a failed request, not cached
        if "403" in str(e) and (today - d).days > 7:  # a recent day may just not be published yet
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('{"none": true}')
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row))
    return row


def cboe_put_call_daily(start: date = DAILY_START, end: date | None = None, workers: int = 16) -> pd.DataFrame:
    """Per-day Cboe volume and open interest from `start`: one small JSON per business day, cached forever."""
    today = datetime.now(UTC).date()
    days = [d.date() for d in pd.bdate_range(start, end or today - timedelta(days=1))]
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(lambda d: _pc_day(d, today), days))
    got = {pd.Timestamp(d): r for d, r in zip(days, rows, strict=True) if r}
    return pd.DataFrame.from_dict(got, orient="index").sort_index()


def with_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """Add {total,equity,index}_pc (put volume / call volume) and {total,equity,index}_oi_pc where OI exists."""
    out = df.copy()
    for k in ("total", "equity", "index"):
        out[f"{k}_pc"] = out[f"{k}_put_vol"] / out[f"{k}_call_vol"].replace(0, np.nan)
        if f"{k}_put_oi" in out:
            out[f"{k}_oi_pc"] = out[f"{k}_put_oi"] / out[f"{k}_call_oi"].replace(0, np.nan)
    return out


def put_call_history(end: date | None = None) -> pd.DataFrame:
    """Frozen Cboe csv (2006-11 to 2019-10-04) followed by the daily JSON (2019-10-07 on). OI only in the second part."""
    old = cboe_put_call_legacy()
    new = cboe_put_call_daily(end=end)
    return with_ratios(pd.concat([old[old.index <= LEGACY_END], new[new.index > LEGACY_END]]))


def deribit_dvol(currency: str = "BTC", ttl: float = 6 * 3600) -> pd.Series:
    """Daily DVOL close (annualised 30-day implied vol, %), indexed by the UTC date of the candle. Today's candle,
    still open, is dropped. A candle dated D closes at 00:00 UTC of D+1, so it is known before the D+1 daily bar opens."""
    path = CACHE / f"dvol-{currency}.json"
    if path.exists() and time.time() - path.stat().st_mtime < ttl:
        rows = json.loads(path.read_text())
    else:
        rows, end = {}, int(time.time() * 1000)
        while True:  # the API returns at most the 1000 newest candles before end_timestamp
            res = get_json(DERIBIT + "get_volatility_index_data",
                           {"currency": currency, "start_timestamp": DVOL_START_MS, "end_timestamp": end,
                            "resolution": "1D"})["result"]["data"]
            new = {int(r[0]): float(r[4]) for r in res if int(r[0]) not in rows}
            if not new:
                break
            rows.update(new)
            end = min(new) - 1
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({str(k): v for k, v in rows.items()}))
    s = pd.Series({pd.Timestamp(int(k), unit="ms"): v for k, v in rows.items()}, name=f"DVOL-{currency}").sort_index()
    return s[s.index < pd.Timestamp(datetime.now(UTC).date())]


def deribit_book(currency: str = "BTC") -> dict[str, Any]:
    """Live option book summary (put/call open interest and 24h volume, 25-delta risk reversal near 30 days).
    Also saved under the cache by UTC date, so snapshots taken daily become a history that Deribit does not publish."""
    rows = get_json(DERIBIT + "get_book_summary_by_currency", {"currency": currency, "kind": "option"})["result"]
    out = book_summary(rows, datetime.now(UTC))
    path = CACHE / "deribit-book" / f"{currency}-{datetime.now(UTC).date().isoformat()}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out))
    return out


# signals (pure; each value at t uses data up to and including t only) -------------------------------------------------

def trailing_rank(s: pd.Series, window: int = 252) -> pd.Series:
    """Mid-rank in [0, 1] of today's value among the last `window` observations (today included), NaN until the
    window is full. Missing values are skipped, so a gap does not leak or blank the next 252 days."""
    x = s.dropna()
    v = x.to_numpy(float)
    out = np.full(len(v), np.nan)
    if len(v) >= window:
        w = np.lib.stride_tricks.sliding_window_view(v, window)
        last = w[:, -1:]
        out[window - 1:] = ((w < last).sum(1) + 0.5 * (w == last).sum(1)) / window
    return pd.Series(out, x.index, name=s.name).reindex(s.index)


def extremes(rank: pd.Series, hi: float = 0.9, lo: float = 0.1) -> pd.Series:
    """+1 where the trailing rank is in the top tail (>= hi), -1 in the bottom tail (<= lo), else 0 (NaN rank = 0)."""
    return pd.Series(np.where(rank >= hi, 1, np.where(rank <= lo, -1, 0)), rank.index, name=rank.name)


def term_ratio(short: pd.Series, long: pd.Series) -> pd.Series:
    """VIX / VIX3M on the dates both exist. Above 1 is backwardation (near-term fear above 3-month), below 1 contango."""
    return (short / long).dropna()


def term_state(ratio: pd.Series, band: float = 0.0) -> pd.Series:
    """'backwardation' if ratio > 1 + band, 'contango' if ratio < 1 - band, else 'flat'."""
    return pd.Series(np.where(ratio > 1 + band, "backwardation", np.where(ratio < 1 - band, "contango", "flat")),
                     ratio.index, name="state")


def back_in_contango(ratio: pd.Series, min_spell: int = 3) -> pd.Series:
    """True on the first day the ratio is below 1 after at least `min_spell` consecutive days above 1."""
    back = (ratio > 1).to_numpy()
    run, out = 0, np.zeros(len(back), bool)
    for i, b in enumerate(back):
        out[i] = (not b) and run >= min_spell and bool(ratio.iloc[i] < 1)
        run = run + 1 if b else 0
    return pd.Series(out, ratio.index, name="back_in_contango")


def skew_state(skew: pd.Series, window: int = 252, hi: float = 0.9, lo: float = 0.1) -> pd.Series:
    """Cboe SKEW index state by trailing rank: +1 top decile (tail hedging rich), -1 bottom decile, 0 otherwise."""
    return extremes(trailing_rank(skew, window), hi, lo)


def max_pain(strikes: np.ndarray, call_oi: np.ndarray, put_oi: np.ndarray) -> float:
    """Strike where the total payout to option holders at expiry is smallest (the writers' best settlement)."""
    o = np.argsort(strikes)  # sorted so that a tie goes to the lowest strike
    k, c, p = (np.asarray(a, float)[o] for a in (strikes, call_oi, put_oi))
    pay = [(c * np.maximum(s - k, 0) + p * np.maximum(k - s, 0)).sum() for s in k]
    return float(k[int(np.argmin(pay))])


# crypto option book (pure) --------------------------------------------------------------------------------------------

def _phi(x: np.ndarray) -> np.ndarray:
    return 0.5 * (1 + np.vectorize(erf)(x / sqrt(2)))


def _delta_abs(fwd: float, k: np.ndarray, iv: np.ndarray, t: float) -> np.ndarray:
    """|delta| of an out-of-the-money option on the forward (Black 76, r = 0): N(-|d1|)-side magnitude."""
    d1 = (np.log(fwd / k) + 0.5 * iv**2 * t) / (iv * sqrt(t))
    return _phi(np.where(k >= fwd, d1, -d1))


def rr25(strike: np.ndarray, iv: np.ndarray, fwd: float, t: float) -> dict[str, float] | None:
    """25-delta risk reversal and butterfly (vol points) from one expiry. iv in % per strike; OTM options only:
    puts below the forward, calls at or above it. None if the strikes do not reach 25 delta on both sides."""
    k, v = np.asarray(strike, float), np.asarray(iv, float) / 100
    ok = np.isfinite(v) & (v > 0) & (k > 0)
    k, v = k[ok], v[ok]
    if len(k) < 6 or t <= 0:
        return None
    d = _delta_abs(fwd, k, v, t)
    put, call = k < fwd, k >= fwd
    if put.sum() < 2 or call.sum() < 2:
        return None
    leg = {}
    for name, m in (("put", put), ("call", call)):
        o = np.argsort(d[m])
        if not d[m][o][0] <= 0.25 <= d[m][o][-1]:
            return None
        leg[name] = float(np.interp(0.25, d[m][o], v[m][o]))
    o = np.argsort(k)
    atm = float(np.interp(log(fwd), np.log(k[o]), v[o]))
    return {"rr25": 100 * (leg["call"] - leg["put"]), "fly25": 100 * ((leg["call"] + leg["put"]) / 2 - atm),
            "iv_atm": 100 * atm, "iv_put25": 100 * leg["put"], "iv_call25": 100 * leg["call"]}


_NAME = re.compile(r"^[A-Z]+-(\d{1,2}[A-Z]{3}\d{2})-(\d+(?:\.\d+)?)-([CP])$")


def book_summary(rows: list[dict[str, Any]], now: datetime) -> dict[str, Any]:
    """Pure summary of Deribit's get_book_summary_by_currency rows. Open interest and volume are in underlying units
    (BTC, ETH). Put/call volume is the last 24h and carries no side; put/call OI is a stock of positions, also no side."""
    call_oi = put_oi = call_vol = put_vol = 0.0
    by_exp: dict[str, list[tuple[float, float, float, float]]] = {}
    for r in rows:
        m = _NAME.match(r.get("instrument_name", ""))
        if not m:
            continue
        exp, strike, cp = m.group(1), float(m.group(2)), m.group(3)
        oi, vol = float(r.get("open_interest") or 0), float(r.get("volume") or 0)
        if cp == "C":
            call_oi, call_vol = call_oi + oi, call_vol + vol
        else:
            put_oi, put_vol = put_oi + oi, put_vol + vol
        if r.get("mark_iv") and r.get("underlying_price"):
            by_exp.setdefault(exp, []).append((strike, float(r["mark_iv"]), float(r["underlying_price"]), oi))
    out: dict[str, Any] = {
        "asof": now.isoformat(timespec="minutes"), "n_instruments": len(rows),
        "put_call_oi": put_oi / call_oi if call_oi else None, "put_call_volume_24h": put_vol / call_vol if call_vol else None,
        "call_oi": call_oi, "put_oi": put_oi, "rr25": None}
    best: tuple[float, str] | None = None
    for exp in by_exp:  # expiry with at least 7 days left and closest to 30 days
        t = (datetime.strptime(exp, "%d%b%y").replace(hour=8, tzinfo=UTC) - now).total_seconds() / (365 * 86400)
        if t * 365 >= 7 and (best is None or abs(t * 365 - 30) < abs(best[0] * 365 - 30)):
            best = (t, exp)
    if best:
        t, exp = best
        a = np.array(by_exp[exp])
        res = rr25(a[:, 0], a[:, 1], float(np.median(a[:, 2])), t)
        if res:
            out["rr25"] = {**res, "expiry": exp, "days": round(t * 365, 1)}
    return out
