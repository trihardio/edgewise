"""Binance spot bars for every USDT pair ever listed (delisted included) and a point-in-time top-40 universe.

Crypto strategies round 2 (2026-11-28, vault/30-Research/2026-11-28 Crypto strategies round 2, survivorship-free.md).

Source: Binance's public archive data.binance.vision (no key). The symbol list comes from the archive's S3 listing of
`data/spot/monthly/klines/`, so pairs that were delisted are in it. Each month is one zip; the open month (November
2026) comes from the public REST klines (live pairs) or the archive's daily zips (pairs no longer trading). Spot
archive timestamps are milliseconds up to 2024 and microseconds from 2025; both are read.

Bars are cached per symbol and bar size in data/cache/binance_vision/spot_<tf>/<SYMBOL>.parquet (UTC open time index;
open, high, low, close, volume, quote_volume, trades), closed bars only, end exclusive END.

Point-in-time universe (`pit_members`): on the first day of each month, the 40 pairs with the highest quote volume
(USDT) over the 30 days before it, among pairs that (a) have at least 30 daily bars before that day, (b) traded
(volume > 0) on one of the 3 days before it, (c) are coins: not a stablecoin, fiat, gold token, wrapped copy or
leveraged token (crypto_universe.NOT_COINS / LEVERAGED, plus the older stablecoins below) or a tokenized stock
(a B-suffixed pair first listed from June 2026: NVDAB, MSTRB, SNDKB, ...), and (d) are not pegged
(median absolute daily move over those 30 days at least 0.3%). Membership for month M is known at M's first 00:00 UTC
from bars that closed before it: no lookahead. A strategy may enter a coin only in its member months.

Usage:
  .venv/bin/python -I scripts/research/crypto_pit_data.py fetch --tf 1d          # every USDT pair, daily
  .venv/bin/python -I scripts/research/crypto_pit_data.py fetch --tf 4h --members  # 4h for every coin ever a member
  .venv/bin/python -I scripts/research/crypto_pit_data.py sanity --tf 1d
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from edgewise.data.crypto_universe import LEVERAGED, NOT_COINS

CACHE = ROOT / "data" / "cache" / "binance_vision"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CDN = "https://data.binance.vision"
REST = "https://api.binance.com/api/v3/klines"
END = pd.Timestamp("2026-11-28", tz="UTC")          # exclusive: the last daily bar is 2026-11-27 (closed)
OPEN_MONTH = pd.Timestamp("2026-11-01", tz="UTC")   # not yet in the monthly archive
UA = {"User-Agent": "research-client/0.1"}
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades",
        "tb_base", "tb_quote", "ignore"]
# older USD-pegged and fiat bases on Binance spot that crypto_universe.NOT_COINS (built from today's list) lacks
MORE_NOT_COINS = {"USDS", "USDSB", "PAX", "SUSD", "BKRW", "BIDR", "IDRT", "BVND", "NGN", "RUB", "UAH", "ZAR", "USTC",
                  "FRAX", "LUSD", "GUSD", "HUSD", "USDK", "USDJ", "VAI", "EURC", "USDF", "USDQ"}
TOP_N, RANK_DAYS, MIN_DAYS, ALIVE_DAYS, PEG_MOVE = 40, 30, 30, 3, 0.003
TOKENIZED_FROM = pd.Timestamp("2026-06-01", tz="UTC")


def _get(url: str, tries: int = 4) -> bytes | None:
    """Bytes, or None for a 404. Retries other errors with a short back-off."""
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return None
            time.sleep(1.5 * (k + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(1.5 * (k + 1))
    raise RuntimeError(f"failed after {tries} tries: {url}")


def _list(prefix: str, delimiter: bool) -> list[str]:
    """Every key (or common prefix) under `prefix` in the archive bucket, following S3 pagination."""
    out, marker = [], ""
    while True:
        q = f"{S3}?prefix={prefix}" + ("&delimiter=/" if delimiter else "") + (f"&marker={marker}" if marker else "")
        xml = (_get(q) or b"").decode("utf-8")
        got = re.findall(r"<Prefix>([^<]+)</Prefix>", xml)[1:] if delimiter else re.findall(r"<Key>([^<]+)</Key>", xml)
        out += got
        nxt = re.search(r"<NextMarker>([^<]+)</NextMarker>", xml)
        if "<IsTruncated>true</IsTruncated>" not in xml:
            return out
        marker = nxt.group(1) if nxt else got[-1]


def is_coin(sym: str) -> bool:
    base = sym[:-4]
    return (sym.endswith("USDT") and bool(re.fullmatch(r"[A-Z0-9]{2,15}", base)) and base not in NOT_COINS
            and base not in MORE_NOT_COINS and not LEVERAGED.search(base))


def symbols(refresh: bool = False) -> list[str]:
    """Every Binance spot USDT pair in the archive (delisted included), coins only."""
    f = CACHE / "spot_symbols.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text())
    syms = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p in _list("data/spot/monthly/klines/", True))
    syms = [s for s in syms if is_coin(s)]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(syms))
    return syms


def _parse(raw: bytes) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        txt = z.read(name).decode("utf-8")
    lines = [ln for ln in txt.splitlines() if ln and ln[0].isdigit()]  # some files carry a header row
    return _frame([ln.split(",") for ln in lines])


def _frame(rows: list[list]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=COLS[1:6] + ["quote_volume", "trades"])
    df = pd.DataFrame([r[:12] for r in rows], columns=COLS).apply(pd.to_numeric, errors="coerce")
    t = df["open_time"].astype("int64")
    t = np.where(t > 10**14, t // 1000, t)  # microseconds (spot archive from 2025) to milliseconds
    df.index = pd.to_datetime(t, unit="ms", utc=True)
    df.index.name = "time"
    return df[["open", "high", "low", "close", "volume", "quote_volume", "trades"]]


def _open_month(sym: str, tf: str) -> pd.DataFrame:
    """November 2026 so far: REST for a live pair, else the archive's daily zips."""
    start, end = int(OPEN_MONTH.timestamp() * 1000), int(END.timestamp() * 1000) - 1
    raw = _get(f"{REST}?symbol={sym}&interval={tf}&startTime={start}&endTime={end}&limit=1000")
    if raw:
        return _frame(json.loads(raw))
    parts = []
    for d in pd.date_range(OPEN_MONTH, END - pd.Timedelta("1D"), freq="1D"):
        z = _get(f"{CDN}/data/spot/daily/klines/{sym}/{tf}/{sym}-{tf}-{d:%Y-%m-%d}.zip")
        if z:
            parts.append(_parse(z))
    return pd.concat(parts) if parts else _frame([])


def fetch_symbol(sym: str, tf: str, refresh: bool = False) -> pd.DataFrame | None:
    out = CACHE / f"spot_{tf}" / f"{sym}.parquet"
    if out.exists() and not refresh:
        return pd.read_parquet(out)
    keys = [k for k in _list(f"data/spot/monthly/klines/{sym}/{tf}/", False) if k.endswith(".zip")]
    parts = []
    for k in keys:
        raw = _get(f"{CDN}/{k}")
        if raw:
            parts.append(_parse(raw))
    if keys and keys[-1].endswith(f"{OPEN_MONTH - pd.Timedelta('1D'):%Y-%m}.zip"):  # alive at the end of October
        parts.append(_open_month(sym, tf))
    if not parts:
        return None
    df = pd.concat(parts)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index + pd.Timedelta(tf.replace("d", "D")) <= END]  # closed bars only
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out)
    return df


def load(sym: str, tf: str = "1d") -> pd.DataFrame | None:
    f = CACHE / f"spot_{tf}" / f"{sym}.parquet"
    return pd.read_parquet(f) if f.exists() else None


def fetch_all(syms: list[str], tf: str, workers: int = 12) -> None:
    t0, done = time.time(), 0
    with ThreadPoolExecutor(workers) as ex:
        for _ in ex.map(lambda s: fetch_symbol(s, tf), syms):
            done += 1
            if done % 50 == 0:
                print(f"{done}/{len(syms)} {time.time() - t0:.0f}s", flush=True)
    print(f"done {len(syms)} {tf} in {time.time() - t0:.0f}s")


# ── funding (USDT-M perps, idea C3) ────────────────────────────────────────────────
FAPI_FUNDING = "https://fapi.binance.com/fapi/v1/fundingRate"


def perp_of(sym: str, perps: set[str]) -> str | None:
    """The USDT-M perp of a spot pair (PEPEUSDT -> 1000PEPEUSDT); None when the coin never had one."""
    base = sym[:-4]
    return next((p for p in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT", f"1M{base}USDT") if p in perps), None)


def perp_symbols(refresh: bool = False) -> set[str]:
    f = CACHE / "um_funding_symbols.json"
    if f.exists() and not refresh:
        return set(json.loads(f.read_text()))
    syms = sorted(p.rstrip("/").rsplit("/", 1)[-1] for p in _list("data/futures/um/monthly/fundingRate/", True))
    f.write_text(json.dumps(syms))
    return set(syms)


def fetch_funding(perp: str, refresh: bool = False) -> pd.DataFrame | None:
    """Every funding settlement of a USDT-M perp: index = settlement time (UTC), column rate (a fraction)."""
    out = CACHE / "funding" / f"{perp}.parquet"
    if out.exists() and not refresh:
        return pd.read_parquet(out)
    rows = []
    for k in [k for k in _list(f"data/futures/um/monthly/fundingRate/{perp}/", False) if k.endswith(".zip")]:
        raw = _get(f"{CDN}/{k}")
        if not raw:
            continue
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            txt = z.read(next(n for n in z.namelist() if n.endswith(".csv"))).decode("utf-8")
        for ln in txt.splitlines():
            p = ln.split(",")
            if p and p[0].isdigit():
                rows.append((int(p[0]), float(p[-1])))  # calc_time, funding_interval_hours, last_funding_rate
    start = int(OPEN_MONTH.timestamp() * 1000)
    raw = _get(f"{FAPI_FUNDING}?symbol={perp}&startTime={start}&limit=1000")
    if raw:
        rows += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in json.loads(raw)]
    if not rows:
        return None
    df = pd.DataFrame(rows, columns=["t", "rate"])
    df.index = pd.to_datetime(df.pop("t"), unit="ms", utc=True)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    df = df[df.index < END]
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out)
    return df


# ── point-in-time universe ──────────────────────────────────────────────────────
def pit_members(top_n: int = TOP_N, refresh: bool = False) -> dict[str, list[str]]:
    """{'YYYY-MM': [symbols]} for every month from 2017-09 to 2026-11 (rules in the module docstring)."""
    f = CACHE / f"pit_top{top_n}.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text())
    qv, cl, vol = {}, {}, {}
    for s in symbols():
        d = load(s, "1d")
        if d is None or d.empty or (s[:-4].endswith("B") and d.index[0] >= TOKENIZED_FROM):
            continue  # tokenized stocks (NVDAB, MSTRB, SNDKB, ...): Binance lists them from June 2026 with a B suffix
        qv[s], cl[s], vol[s] = d["quote_volume"], d["close"], d["volume"]
    QV, CL, VOL = pd.DataFrame(qv), pd.DataFrame(cl), pd.DataFrame(vol)
    out: dict[str, list[str]] = {}
    for m in pd.date_range(pd.Timestamp("2017-09-01", tz="UTC"), OPEN_MONTH, freq="MS"):
        win = QV.loc[(QV.index >= m - pd.Timedelta(days=RANK_DAYS)) & (QV.index < m)]
        hist = CL.loc[CL.index < m]
        n_bars = hist.notna().sum()
        alive = (VOL.loc[(VOL.index >= m - pd.Timedelta(days=ALIVE_DAYS)) & (VOL.index < m)] > 0).any()
        move = CL.loc[(CL.index >= m - pd.Timedelta(days=RANK_DAYS)) & (CL.index < m)].pct_change(fill_method=None).abs().median()
        ok = (n_bars >= MIN_DAYS) & alive & (move >= PEG_MOVE)
        score = win.sum()[ok[ok].index]
        out[f"{m:%Y-%m}"] = list(score.sort_values(ascending=False).index[:top_n])
    f.write_text(json.dumps(out))
    return out


def sanity(tf: str, syms: list[str] | None = None) -> pd.DataFrame:
    """Bar sanity by year (memory bar-sanity-before-backtest): bars, share flat (high = low), open = close, zero or
    missing price fields, zero volume, and gaps (a step longer than one bar)."""
    step = pd.Timedelta(tf.replace("d", "D"))
    rows = []
    for s in syms or symbols():
        d = load(s, tf)
        if d is None or d.empty:
            continue
        gap = pd.Series(d.index).diff().gt(step).to_numpy()
        px0 = (d[["open", "high", "low", "close"]].fillna(0) <= 0).any(axis=1).to_numpy()
        rows.append(pd.DataFrame({"year": d.index.year, "flat": (d["high"] == d["low"]).to_numpy(),
                                  "o_eq_c": (d["open"] == d["close"]).to_numpy(), "px0": px0,
                                  "vol0": (d["volume"] <= 0).to_numpy(), "gap": gap, "sym": s}))
    a = pd.concat(rows)
    g = a.groupby("year")
    return pd.DataFrame({"pairs": g["sym"].nunique(), "bars": g.size(),
                         **{f"{k}_pct": (100 * g[k].mean()).round(3) for k in ("flat", "o_eq_c", "px0", "vol0")},
                         "gaps": g["gap"].sum()})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "members", "sanity"])
    ap.add_argument("--tf", default="1d")
    ap.add_argument("--members", action="store_true", help="only coins that are ever in the point-in-time top 40")
    a = ap.parse_args()
    if a.cmd == "fetch":
        syms = symbols()
        if a.members:
            syms = sorted({s for v in pit_members().values() for s in v} | {"BTCUSDT"})
        fetch_all(syms, a.tf)
    elif a.cmd == "members":
        m = pit_members(refresh=True)
        print(len(m), "months;", len({s for v in m.values() for s in v}), "coins ever a member")
    else:
        print(sanity(a.tf, sorted({s for v in pit_members().values() for s in v}) if a.members else None).to_string())


if __name__ == "__main__":
    main()
