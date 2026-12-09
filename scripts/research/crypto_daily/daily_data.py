"""Inputs of the crypto next-day forecast study (PREREG.md beside this file).

The archive caches of the hourly study stop at 2026-11-01 (crypto_perp_data.END, left alone: the hourly refit owns it).
`fetch` adds what came after from Binance's live API (the app's own download code), plus three free daily series:
  stable   total USD stablecoin supply, DefiLlama stablecoincharts/all (no key)
  fng      Fear & Greed, alternative.me (the brief's `fng_series`)
  macro    Yahoo daily closes: a snapshot of the brief's own cache (`predict.download`), read only
`inputs(end)` returns everything cut so that nothing stamped at or after `end` is in it.

  .venv/bin/python scripts/research/crypto_daily/daily_data.py fetch     # once
  .venv/bin/python scripts/research/crypto_daily/daily_data.py sanity    # flat bars, zero fields and gaps by year
"""

from __future__ import annotations

import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import crypto_hourly_data as extra
import crypto_perp_data as perp

from edgewise.brief import crypto as brief
from edgewise.brief import crypto_daily as daily
from edgewise.brief import crypto_hourly as hourly
from edgewise.brief import predict

DIR = perp.CACHE.parent / "crypto_daily"
ARCHIVE_END = perp.END
H, DAY = hourly.H, daily.DAY
OVERLAP = pd.Timedelta(days=7)  # live hours fetched before ARCHIVE_END, compared with the archive in `sanity`
STABLE_URL = "https://stablecoins.llama.fi/stablecoincharts/all"


def lists() -> dict[str, list[str]]:
    """{month: its 50 coins}: the hourly study's point-in-time lists, then the live forecast's for later months."""
    out = {m: [s for s in v if s != "BTCUSDT"][:hourly.TOP_N] for m, v in perp.members().items()}
    for m, v in json.loads(hourly.MEMBERS.read_text(encoding="utf-8")).items():
        out.setdefault(m, v)
    return out


def fetch() -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    end = pd.Timestamp.now(tz="UTC").floor("D")
    start = ARCHIVE_END - OVERLAP
    hourly._waiting("BTCUSDT", "1h", start, end).to_parquet(DIR / "recent_btc.parquet")
    hourly._waiting("BTCUSDT", "1h", start, end, "premiumIndexKlines")[["close"]].to_parquet(DIR / "recent_prem.parquet")
    raw = hourly._json("/fapi/v1/fundingRate", symbol="BTCUSDT", startTime=hourly._ms(start - 30 * DAY), limit=1000)
    pd.DataFrame({"rate": [float(r["fundingRate"]) for r in raw]},
                 index=pd.to_datetime([int(r["fundingTime"]) for r in raw], unit="ms", utc=True)).to_parquet(DIR / "recent_fund.parquet")

    # open interest and long/short ratio: the archive's daily files, then the live statistics for days not in it yet
    met = extra.metric_days(start, end)[["oi", "ls"]]
    tail = max(met.index[-1] + pd.Timedelta(minutes=5), end - 29 * DAY) if len(met) else end - 29 * DAY
    live = pd.DataFrame({"oi": hourly._five_minutes("openInterestHist", "sumOpenInterest", end - 29 * DAY, end),
                         "ls": hourly._five_minutes("globalLongShortAccountRatio", "longShortRatio", end - 29 * DAY, end)})
    both = met.index.intersection(live.index)
    print(f"metrics: archive to {met.index[-1] if len(met) else None}, live rows {len(live)}, overlap {len(both)} rows, "
          f"largest relative difference {((met.loc[both] - live.loc[both]).abs() / met.loc[both]).max().round(6).to_dict()}")
    pd.concat([met, live[live.index >= tail]]).to_parquet(DIR / "recent_metrics.parquet")

    ls = lists()
    months = [m for m in ls if pd.Timestamp(f"{m}-01", tz="UTC") >= ARCHIVE_END]
    coins = sorted({s for m in months for s in ls[m]})

    def close(sym: str) -> pd.Series:
        return hourly._waiting(sym, "1h", start, end)["close"]  # raises: a failed coin stops the fetch, never skipped

    with ThreadPoolExecutor(4) as ex:
        closes = pd.DataFrame(dict(zip(coins, ex.map(close, coins), strict=True)))
    closes.to_parquet(DIR / "recent_closes.parquet")
    print(f"recent: {start} to {end}, months {months}, {len(coins)} coins, hours per coin min {int(closes.notna().sum().min())}")

    req = urllib.request.Request(STABLE_URL, headers={"User-Agent": "research-client/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rows = json.loads(r.read())
    if not isinstance(rows, list) or len(rows) < 1000 or "totalCirculatingUSD" not in rows[-1]:
        raise SystemExit(f"DefiLlama answered something else than the supply history: {str(rows)[:200]}")
    s = pd.Series({pd.Timestamp(int(x["date"]), unit="s", tz="UTC"): float((x.get("totalCirculatingUSD") or {}).get("peggedUSD") or 0)
                   for x in rows}).sort_index()
    s.rename("usd").to_frame().to_parquet(DIR / "stable.parquet")
    brief.fng_series(0).rename("fng").to_frame().to_parquet(DIR / "fng.parquet")
    px = predict.finished(pd.read_parquet(predict.PRICES), end)[list(daily.MACRO)]
    px.to_parquet(DIR / "macro.parquet")
    print(f"stable {s.index[0]:%Y-%m-%d} to {s.index[-1]:%Y-%m-%d}; macro to {px.dropna(how='all').index[-1]:%Y-%m-%d}")


def patch() -> None:
    """Hours the archive lacks for Bitcoin (one, in 2024): the live API has them, for Bitcoin and that month's coins."""
    b = perp.load("BTCUSDT", "1h")
    missing = pd.date_range(b.index[0], b.index[-1], freq="h").difference(b.index)
    ls, rows, closes, failed = lists(), [], {}, []
    for h in missing:
        rows.append(hourly._waiting("BTCUSDT", "1h", h, h + H))
        for sym in ls[f"{h:%Y-%m}"]:
            try:
                closes[h, sym] = float(hourly._waiting(sym, "1h", h, h + H)["close"].iloc[0])
            except Exception as e:  # noqa: BLE001 - a coin delisted since has no live candles: listed, not hidden
                failed.append(f"{sym} ({type(e).__name__})")
    pd.concat(rows).to_parquet(DIR / "patch_btc.parquet")
    pd.Series(closes).unstack().to_parquet(DIR / "patch_closes.parquet")
    print(f"patched {len(missing)} missing Bitcoin hours {[str(h) for h in missing]}; coins without that hour: {failed}")


def _join(old: pd.DataFrame | pd.Series, new: pd.DataFrame | pd.Series):
    """The archive before ARCHIVE_END, the live download from it on."""
    return pd.concat([old[old.index < ARCHIVE_END], new[new.index >= ARCHIVE_END]])


def btc_1h() -> pd.DataFrame:
    b = _join(perp.load("BTCUSDT", "1h"), pd.read_parquet(DIR / "recent_btc.parquet"))
    b = pd.concat([b, pd.read_parquet(DIR / "patch_btc.parquet")]).sort_index()
    return b.reindex(pd.date_range(b.index[0], b.index[-1], freq="h"))


def alt_closes() -> pd.DataFrame:
    """1h closes of every coin that was ever in a month's list, on Bitcoin's unbroken hourly index."""
    coins = sorted({s for v in lists().values() for s in v})
    new = pd.read_parquet(DIR / "recent_closes.parquet")
    old = pd.DataFrame({s: d["close"] for s in coins if (d := perp.load(s, "1h")) is not None})
    both = _join(old, new.reindex(columns=old.columns.union(new.columns))).reindex(btc_1h().index)
    return both.combine_first(pd.read_parquet(DIR / "patch_closes.parquet"))[both.columns]


def inputs(end: pd.Timestamp) -> dict:
    """What `daily.feature_groups` takes, holding nothing stamped at or after `end` (00:00 UTC of a day)."""
    cut = lambda s: s[s.index < end]
    b, closes = cut(btc_1h()), cut(alt_closes())
    alts = hourly.basket(closes, lists())
    fund = cut(_join(pd.read_parquet(perp.CACHE / "funding" / "BTCUSDT.parquet")["rate"], pd.read_parquet(DIR / "recent_fund.parquet")["rate"]))
    met = cut(_join(extra.metrics()[["oi", "ls"]], pd.read_parquet(DIR / "recent_metrics.parquet")))
    prem = cut(_join(extra.premium()["premium"], pd.read_parquet(DIR / "recent_prem.parquet")["close"]))
    macro = pd.read_parquet(DIR / "macro.parquet")
    d = daily.day_bars(b)
    fng = cut(pd.read_parquet(DIR / "fng.parquet")["fng"])
    return {"d": d, "b": b, "alts": alts, "fund": fund[~fund.index.duplicated()], "prem": prem, "oi": met["oi"], "ls": met["ls"],
            "fng": fng, "stable": cut(pd.read_parquet(DIR / "stable.parquet")["usd"]),
            "macro": macro[macro.index < end.tz_localize(None)], "v_alt": alt_verdict(d, closes, fund, fng)}


def alt_verdict(d: pd.DataFrame, closes: pd.DataFrame, fund: pd.Series, fng: pd.Series) -> pd.Series:
    """`daily.alt_verdict` on each day's last hourly close."""
    last = closes[closes.index.hour == 23]
    return daily.alt_verdict(d, last.set_axis(last.index.floor("D")).reindex(d.index), lists(), fund, fng)


def sanity() -> None:
    b = btc_1h()
    yr = b.index.year
    print("Bitcoin 1h by year: hours, missing, flat (high = low), zero volume")
    print(pd.DataFrame({"hours": b["close"].groupby(yr).size(), "missing": b["close"].isna().groupby(yr).sum(),
                        "flat": (b["high"] == b["low"]).groupby(yr).sum(), "zero_vol": (b["quote_volume"] == 0).groupby(yr).sum()}).T.to_string())
    old, new = perp.load("BTCUSDT", "1h"), pd.read_parquet(DIR / "recent_btc.parquet")
    both = old.index.intersection(new.index)
    print(f"live against archive on {len(both)} hours before {ARCHIVE_END:%Y-%m-%d}: largest difference "
          f"{(old.loc[both] - new.loc[both, old.columns]).abs().max().round(8).to_dict()}")
    full = inputs(b.index[-1] + H)
    a, d = full["alts"], full["d"]
    print("\nAlts basket by year: hours with fewer than 20 coins, median coins; Bitcoin days missing; alts days without all 24 hours")
    aday = daily._intraday(np.log1p(a["ret"]))["rv"]
    print(pd.DataFrame({"thin_hours": (a["n"] < hourly.MIN_COINS).groupby(a.index.year).sum(), "median_n": a["n"].groupby(a.index.year).median(),
                        "btc_days_missing": d["close"].isna().groupby(d.index.year).sum(),
                        "alt_days_missing": aday.isna().groupby(aday.index.year).sum()}).T.to_string())
    for name in ("fund", "prem", "oi", "ls"):
        s = full[name].dropna()
        gap = s.index.to_series().diff().dt.total_seconds() / 3600
        print(f"{name}: {s.index[0]:%Y-%m-%d} to {s.index[-1]:%Y-%m-%d %H:%M}, rows by year {s.groupby(s.index.year).size().to_dict()}, "
              f"zeros {int((s == 0).sum())}, largest gap {gap.max():.1f}h, gaps over a day {int((gap > 24).sum())}")
    s = full["stable"]
    step = np.log(s.where(s > 0)).diff()
    print(f"stable: {s.index[0]:%Y-%m-%d} to {s.index[-1]:%Y-%m-%d}, stamps not at 00:00 {int((s.index != s.index.floor('D')).sum())}, "
          f"zeros {int((s <= 0).sum())}, gaps over a day {int((s.index.to_series().diff() > DAY).sum())}, "
          f"day moves over 2% since 2020: {int((step[step.index.year >= 2020].abs() > 0.02).sum())}")
    f = full["fng"]
    print(f"fng: {f.index[0]:%Y-%m-%d} to {f.index[-1]:%Y-%m-%d}, days missing since 2020 "
          f"{int(len(pd.date_range(pd.Timestamp('2020-01-01', tz='UTC'), f.index[-1])) - (f.index >= '2020-01-01').sum())}")
    m = full["macro"]
    m = m[m.index >= "2020-01-01"]
    days = pd.bdate_range(m.index[0], m.index[-1])
    print("macro since 2020: weekdays without a bar", {c: int(m[c].reindex(days).isna().sum()) for c in m}, "zero or negative",
          {c: int((m[c] <= 0).sum()) for c in m}, "unchanged from the bar before", {c: int((m[c].dropna().diff() == 0).sum()) for c in m},
          "last bar", str(m.dropna(how="all").index[-1].date()))
    v = full["v_alt"]
    print(f"alts verdict net: days with a value {int(v.notna().sum())} from {v.dropna().index[0]:%Y-%m-%d}, counts {v.value_counts().sort_index().to_dict()}")


if __name__ == "__main__":
    steps = {"fetch": fetch, "patch": patch, "sanity": sanity}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(f"usage: daily_data.py {'|'.join(steps)}")
    steps[sys.argv[1]]()
