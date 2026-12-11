"""Round 13 shared loader for the Kaggle set muamkh/ihsgstockdata (see fetch_kaggle.py).

Returns bars in the app's own shape (what `edgewise.data.market.load_ohlcv` gives): a UTC DatetimeIndex named
`time`, float columns open/high/low/close/volume, bar stamped at its START.

What the files are (measured 2026-12-11, `audit()` below; numbers in data/results/research/idx_round13/audit.json):
- hourly/<CODE>.csv   2020-04-16 .. 2023-01-06, Jakarta wall time, header `timestamp,open,low,high,close,volume`
  (low BEFORE high). The scraper wrote a fixed grid of 8 rows a day, 09:00 .. 16:00.
  The 12:00 and 16:00 rows never carry volume: they are grid filler, dropped here.
  The whole window sits inside the pandemic trading hours. Measured on BBCA's minute bars (293 days, all five
  weekdays alike): trades 09:00-11:29 and 13:30 to about 14:49, then the closing print at 15:00-15:14. So a real
  day has at most 6 hourly bars: 09, 10, 11, 13, 14 and 15 (the 15:00 bar is the closing auction, flat on 84% of
  bars). The app's live Yahoo bars (2024-12 on) run to a 16:00 closing-auction bar instead. A rule that names an
  hour must say which regime it means; prefer session-relative wording (first bar, last bar before the close).
- minutes/<CODE>.csv  2021-11-01 .. 2023-01-06, same header and clock.
- Prices are split-adjusted as of the scraper's first pull and NOT dividend-adjusted. A split after the first pull
  shows as a one-bar jump: `jumps()` lists them; drop trades that span one.
- Zero-volume rows are grid filler (copies of the bar before) and are dropped. One exception, a Yahoo quirk that
  the app's live bars share: the 09:00 hourly bar often has volume 0 although it traded (79% of 09:00 bars over all
  stocks here, 91% of BBCA's in the live cache), so it is kept when it has a range and the day traded later.
  Never build a rule on the 09:00 bar's volume.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "data" / "cache" / "kaggle_ihsg"
TZ = "Asia/Jakarta"
HOUR_GRID = (9, 10, 11, 13, 14, 15)  # real hourly bars in the pandemic-hours window


def codes(kind: str = "hourly") -> list[str]:
    return sorted(p.stem for p in (BASE / kind).glob("*.csv"))


def _raw(kind: str, code: str) -> pd.DataFrame:
    df = pd.read_csv(BASE / kind / f"{code}.csv")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.dropna(subset=["open", "high", "low", "close"]).drop_duplicates("timestamp").sort_values("timestamp")
    px = df[["open", "high", "low", "close"]]
    # Bad prints, measured: rows of zeros on illiquid names (Dec 2022) and a low/close of 1 in the 15:00 bar of
    # 2022-06-24 on 128 stocks. No bar can range beyond the auto-rejection bands (35% up at most), so a bar whose
    # low or close is under half its open, or whose high is over twice it, is a bad print and is dropped.
    bad = (px.min(axis=1) <= 0) | (px[["low", "close"]].min(axis=1) < 0.5 * px["open"]) | (px["high"] > 2 * px["open"])
    df = df[~bad]
    return df[["timestamp", "open", "high", "low", "close", "volume"]]


def _finish(df: pd.DataFrame) -> pd.DataFrame:
    out = df.set_index("timestamp")[["open", "high", "low", "close", "volume"]].astype(float)
    out.index = out.index.tz_localize(TZ).tz_convert("UTC")
    out.index.name = "time"
    return out


def _traded(df: pd.DataFrame, hourly_bars: bool) -> pd.DataFrame:
    """Keep bars that traded. A zero-volume row is grid filler (a copy of the bar before it), with one exception:
    Yahoo often gives the 09:00 hourly bar volume 0 although it traded, so that bar is kept when it has a range
    and the day traded later."""
    traded = df["volume"] > 0
    if not hourly_bars:
        return df[traded]
    day_traded = traded.groupby(df["timestamp"].dt.normalize()).transform("any")
    first = (df["timestamp"].dt.hour == 9) & (df["high"] != df["low"]) & day_traded
    return df[traded | first]


@lru_cache(maxsize=64)
def hourly(code: str) -> pd.DataFrame:
    df = _raw("hourly", code)
    ts = df["timestamp"]
    return _finish(_traded(df[(ts.dt.minute == 0) & ts.dt.hour.isin(HOUR_GRID)], True))


@lru_cache(maxsize=8)
def minutes(code: str) -> pd.DataFrame:
    df = _raw("minutes", code)
    hm = df["timestamp"].dt.hour * 60 + df["timestamp"].dt.minute
    return _finish(_traded(df[(hm >= 9 * 60) & (hm <= 15 * 60 + 15)], False))


def resample(minute_bars: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Session-anchored bars (e.g. '5min', '15min', '30min') from minute bars; bars never span the lunch break
    or a day, because bins with no trade are dropped."""
    local = minute_bars.tz_convert(TZ)
    g = local.resample(rule, label="left", closed="left")
    out = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                        "close": g["close"].last(), "volume": g["volume"].sum()}).dropna(subset=["open"])
    out.index = out.index.tz_convert("UTC")
    out.index.name = "time"
    return out


def jumps(bars: pd.DataFrame, limit: float = 0.40) -> pd.DataFrame:
    """Day-over-day close-to-open moves beyond `limit`: more than any auto-rejection band allowed in the window
    (35% up, 7% down), so a split, a reverse split or a bad print, never a tradable move."""
    local = bars.tz_convert(TZ)
    day = local.index.normalize()
    first = local.groupby(day)["open"].first()
    last = local.groupby(day)["close"].last()
    gap = first / last.shift(1) - 1
    bad = gap[gap.abs() > limit]
    return pd.DataFrame({"gap": bad.round(4), "prev_close": last.shift(1)[bad.index], "open": first[bad.index]})


def audit(kind: str = "hourly") -> dict:
    """Counts over every file: rows kept and dropped, filler rows that carry volume, days, zero-volume and flat
    shares by hour, split-like jumps. Writes data/results/research/idx_round13/audit_<kind>.json."""
    res: dict = {"kind": kind, "files": 0, "rows_raw": 0, "rows_kept": 0, "filler_with_volume": 0, "days": 0,
                 "first": None, "last": None, "by_hour": {}, "jumps": {}, "empty": []}
    hours: dict[int, list[int]] = {}
    for code in codes(kind):
        raw = _raw(kind, code)
        res["files"] += 1
        res["rows_raw"] += len(raw)
        if kind == "hourly":
            filler = raw[raw["timestamp"].dt.hour.isin((12, 16))]
            res["filler_with_volume"] += int((filler["volume"] > 0).sum())
        bars = hourly(code) if kind == "hourly" else minutes(code)
        if kind == "hourly":
            hourly.cache_clear()
        else:
            minutes.cache_clear()
        if bars.empty:
            res["empty"].append(code)
            continue
        res["rows_kept"] += len(bars)
        local = bars.tz_convert(TZ)
        res["days"] += int(local.index.normalize().nunique())
        f, last = str(local.index[0])[:16], str(local.index[-1])[:16]
        res["first"] = f if res["first"] is None else min(res["first"], f)
        res["last"] = last if res["last"] is None else max(res["last"], last)
        if kind == "hourly":
            for h, grp in local.groupby(local.index.hour):
                a = hours.setdefault(int(h), [0, 0, 0])
                a[0] += len(grp)
                a[1] += int((grp["volume"] == 0).sum())
                a[2] += int((grp["high"] == grp["low"]).sum())
        j = jumps(bars)
        if len(j):
            res["jumps"][code] = [[str(i)[:10], float(r.gap)] for i, r in j.iterrows()]
    res["by_hour"] = {h: {"bars": a[0], "zero_volume": round(a[1] / a[0], 3), "flat": round(a[2] / a[0], 3)}
                      for h, a in sorted(hours.items())}
    out = ROOT / "data" / "results" / "research" / "idx_round13"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"audit_{kind}.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    import sys

    r = audit(sys.argv[1] if len(sys.argv) > 1 else "hourly")
    print({k: v for k, v in r.items() if k not in ("jumps", "empty")})
    print("empty files:", len(r["empty"]), r["empty"][:12])
    print("codes with split-like jumps:", len(r["jumps"]), dict(list(r["jumps"].items())[:12]))
    assert np.isfinite(r["rows_kept"])
