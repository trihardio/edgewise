"""Round 14 W1: build the daily panel this workstream reads (2026-12-11). Data only, no results.

- Stocks: today's All IDX listing (`batch.universe_rows("idx_all")`, 838 names, survivorship: delisted names missing),
  Yahoo daily via `load_ohlcv(sym, "1d", "2000-01-01")` with use_cache=False (nothing is written to the app cache),
  closed bars only (`batch.closed_bars`). Split- and dividend-adjusted (the app's daily bars).
- USD/IDR: the ECB reference rates (eurofxref-hist.zip, the source `brief/week.py` uses), USD/IDR = IDR per EUR / USD
  per EUR. Published about 16:00 CET, after the IDX close, so the rate of day t may gate a decision for t+1's open.

Writes, in this folder: cache/panel.parquet (sym, day, open, high, low, close, volume), cache/fetch.json, cache/ecb.csv.
  .venv/bin/python scripts/research/round14/w1_idx_bear/fetch.py stocks | ecb
"""
from __future__ import annotations

import io
import json
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
ECB = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"


def stocks() -> None:
    from edgewise.backtest import batch
    from edgewise.data.market import SourceDown, load_ohlcv

    syms = [s for s, _ in batch.universe_rows("idx_all")]

    def one(s: str):
        why = ""
        for wait in (0, 30, 120, 300):
            time.sleep(wait)
            try:
                df = batch.closed_bars(load_ohlcv(s, "1d", "2000-01-01", None, use_cache=False), "1d", market="idx")
                if df.empty:
                    return s, None, "empty"
                d = df[["open", "high", "low", "close", "volume"]].astype(float).copy()
                d["day"] = df.index.tz_convert("Asia/Jakarta").tz_localize(None).normalize()
                d["sym"] = s
                return s, d.reset_index(drop=True), f"{len(d)} bars"
            except SourceDown as e:
                why = f"source down {str(e)[:60]}"
            except Exception as e:  # noqa: BLE001 - a stock Yahoo has no data for is reported, not fatal
                return s, None, f"error {str(e)[:80]}"
        return s, None, why

    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, syms))
    frames = [d for _, d, _ in out if d is not None]
    panel = pd.concat(frames, ignore_index=True)
    CACHE.mkdir(exist_ok=True)
    panel.to_parquet(CACHE / "panel.parquet", index=False)
    bad = {s: w for s, d, w in out if d is None}
    info = {"listing": len(syms), "loaded": len(frames), "rows": int(len(panel)), "missing": bad,
            "first_day": str(panel["day"].min().date()), "last_day": str(panel["day"].max().date()),
            "written": pd.Timestamp.now(tz="UTC").isoformat()}
    (CACHE / "fetch.json").write_text(json.dumps(info, indent=1))
    print(f"{len(frames)} of {len(syms)} loaded, {len(panel)} rows, {info['first_day']}..{info['last_day']}, "
          f"{len(bad)} missing")


def ecb() -> None:
    import requests  # certifi's CA bundle (urllib fails the ECB certificate here)

    raw = requests.get(ECB, headers={"User-Agent": "research-script"}, timeout=60).content
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        df = pd.read_csv(z.open(z.namelist()[0]))
    df = df[["Date", "USD", "IDR"]].rename(columns={"Date": "day"})
    df["day"] = pd.to_datetime(df["day"])
    df = df.dropna().sort_values("day")
    df["usdidr"] = df["IDR"] / df["USD"]
    assert len(df) > 5000 and df["usdidr"].between(5000, 25000).all(), "ECB payload looks wrong"
    CACHE.mkdir(exist_ok=True)
    df.to_csv(CACHE / "ecb.csv", index=False)
    print(f"ECB {len(df)} days {df['day'].min().date()}..{df['day'].max().date()}, last USD/IDR {df['usdidr'].iloc[-1]:.0f}")


def meta() -> None:
    """Yahoo industry (today's classification) and the dividend history with the split-adjusted, NOT dividend-adjusted
    close (`auto_adjust=False`), for every stock that met the Rp 5 bn floor on any session. Writes cache/meta.json and
    cache/divs.parquet (sym, day, close_raw, dividend)."""
    import yfinance as yf

    p = pd.read_parquet(CACHE / "panel.parquet").sort_values(["sym", "day"])
    val20 = (p["close"] * p["volume"]).groupby(p["sym"]).transform(lambda s: s.rolling(20, min_periods=20).mean())
    syms = sorted(p.loc[val20 >= 5e9, "sym"].unique())

    def one(s: str):
        code = s.split(":")[1]
        for wait in (0, 20, 90):
            time.sleep(wait + 0.3)
            try:
                t = yf.Ticker(f"{code}.JK")
                info = t.info or {}
                h = t.history(period="max", auto_adjust=False, actions=True)
                if h.empty:
                    return s, {"industry": info.get("industry"), "sector": info.get("sector")}, None
                d = pd.DataFrame({"day": h.index.tz_localize(None).normalize(), "close_raw": h["Close"].to_numpy(float),
                                  "dividend": h["Dividends"].to_numpy(float)})
                d["sym"] = s
                return s, {"industry": info.get("industry"), "sector": info.get("sector")}, d
            except Exception as e:  # noqa: BLE001 - retried, then reported
                err = str(e)[:80]
        return s, {"error": err}, None

    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, syms))
    (CACHE / "meta.json").write_text(json.dumps({s: m for s, m, _ in out}, indent=0))
    pd.concat([d for _, _, d in out if d is not None], ignore_index=True).to_parquet(CACHE / "divs.parquet", index=False)
    print(f"{len(syms)} liquid-ever stocks; industry for {sum(bool(m.get('industry')) for _, m, _ in out)}; "
          f"history for {sum(d is not None for _, _, d in out)}")


if __name__ == "__main__":
    {"stocks": stocks, "ecb": ecb, "meta": meta}[sys.argv[1]]()
