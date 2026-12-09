"""Round 11 data: every new series the IHSG call does not use yet, saved under data/cache/brief_r11/.

    .venv/bin/python scripts/research/idx_brief_r11/fetch.py [yahoo] [lse] [bis]

yahoo  daily open/high/low/close/volume, full history: the Asian indexes (for the opening gap on the morning of the
       call), S&P 500 and Nasdaq futures, and a probe of coal / palm-oil / nickel tickers.
lse    S&P 500 futures 1h bars from LSE Data (free plan: the last ten years), in chunks of about eight months.
bis    the Bank for International Settlements' daily policy-rate series for Indonesia.
No outcome of the IHSG is read here.
"""
from __future__ import annotations

import io
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "cache" / "brief_r11"
ASIA = ["^N225", "^KS11", "^AXJO", "^TWII", "^HSI", "000001.SS"]
FUT = ["ES=F", "NQ=F"]
PROBE = ["MTF=F", "NCF=F", "KPO=F", "FCPO=F", "CPO=F", "NI=F", "NICKEL=F", "JJN", "KOL"]


def yahoo() -> None:
    import yfinance as yf

    rows = []
    for sym in ASIA + FUT + PROBE:
        try:
            h = yf.Ticker(sym).history(period="max", interval="1d", auto_adjust=False)
        except Exception as e:  # noqa: BLE001 - a probe that fails is a finding, not a crash
            print(f"{sym:10s} failed: {type(e).__name__}")
            continue
        if h.empty:
            print(f"{sym:10s} no data")
            continue
        h.index = pd.DatetimeIndex(h.index).tz_localize(None).normalize()
        h = h[~h.index.duplicated(keep="last")]
        part = h[["Open", "High", "Low", "Close", "Volume"]].rename(columns=str.lower).assign(symbol=sym)
        rows.append(part.rename_axis("date").reset_index())
        print(f"{sym:10s} {len(h):6d} bars {h.index[0].date()} to {h.index[-1].date()}")
    pd.concat(rows, ignore_index=True).to_parquet(OUT / "yahoo_ohlc.parquet")


def lse_hourly(symbol: str = "SP500") -> None:
    from edgewise.data import lse

    c = lse.client()
    start = pd.Timestamp.now(tz="UTC").normalize() - pd.DateOffset(years=10) + pd.Timedelta(days=2)
    end = pd.Timestamp.now(tz="UTC").normalize() - pd.Timedelta(days=1)  # LSE stores a day after it ends
    parts, a = [], start
    while a < end:
        b = min(a + pd.Timedelta(days=200), end)  # about 3,300 hourly bars, under the 5,000 a read
        lse._take_call()
        rows = c.candles(symbol, "1h", start=a.strftime("%Y-%m-%d"), end=b.strftime("%Y-%m-%d"), limit=5000, market="futures")
        print(f"{a.date()} to {b.date()}: {len(rows)} bars")
        if len(rows) >= 5000:
            raise SystemExit("a chunk hit the 5,000-bar limit: shorten it")
        parts.append(pd.DataFrame(rows))
        a = b
        time.sleep(1.5)
    df = pd.concat(parts, ignore_index=True)
    df["time"] = pd.to_datetime(df["timestamp"], utc=True)  # the bar's first minute, UTC
    df = df.drop_duplicates("time").sort_values("time")[["time", "open", "high", "low", "close", "volume", "trades"]]
    df.to_parquet(OUT / f"lse_{symbol.lower()}_1h.parquet")
    print(len(df), "bars", df["time"].iloc[0], "to", df["time"].iloc[-1])


def bis() -> None:
    url = "https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.ID?format=csv"
    req = urllib.request.Request(url, headers={"User-Agent": "research-script"})
    raw = urllib.request.urlopen(req, timeout=60).read().decode()
    df = pd.read_csv(io.StringIO(raw))
    df.to_parquet(OUT / "bis_policy_id.parquet")
    print(len(df), "rows", list(df.columns)[:12])
    print(df.tail(3).to_string()[:600])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for what in sys.argv[1:] or ["yahoo", "lse", "bis"]:
        {"yahoo": yahoo, "lse": lse_hourly, "bis": bis}[what]()
