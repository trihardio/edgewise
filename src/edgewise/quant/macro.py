"""Free macro series from FRED (no key) and causal regime functions built on them.

Every regime function uses only values known on the date. Raw FRED dates are the REFERENCE date, not the date the
number became public, so `known_on` shifts each series by its publication lag (LAG_DAYS) before anything is computed.
FRED serves the latest revision of each value, not the value first published (that needs ALFRED vintages): small
errors for CPI and the Fed balance sheet, none for market rates. Say so wherever a result is quoted.
"""
from __future__ import annotations

import io
import time
import urllib.request
from collections.abc import Callable
from pathlib import Path

import pandas as pd

from edgewise.data.market import CACHE, DataError

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
FRED_CACHE = CACHE / "learn" / "fundamentals"

# Calendar days from the reference date to the day a trader could first use the value. Conservative on purpose.
LAG_DAYS: dict[str, int] = {
    "DGS10": 1, "DGS2": 1, "DGS3MO": 1, "DFII10": 1, "DGS1": 1,  # H.15 yields: posted the next business day
    "DFEDTARU": 1, "DFEDTARL": 1,                      # Fed target range: set at the FOMC, effective the next day
    "EFFR": 1, "SOFR": 1,                              # New York Fed reference rates: published 08:00-09:00 ET next day
    "RRPONTSYD": 1,                                    # New York Fed operations: next morning
    "BAA10Y": 1, "BAMLH0A0HYM2": 1,                    # credit spreads: next day
    "DTWEXBGS": 7,                                     # H.10 broad dollar: weekly release, up to a week late
    "WALCL": 2, "WTREGEN": 2,                          # H.4.1: Wednesday level, out Thursday 16:30 ET, usable Friday
    # CPI: dated the 1st of the reference month; on ALFRED release dates since 2007, 28% came after day 45 (up to
    # 14 days later, shutdowns) and 235 of 238 within day 52 (round 9, 2026-12-05). UNRATE: not measured.
    "CPIAUCSL": 52, "UNRATE": 45,
    "USREC": 365,                                      # NBER announces peaks and troughs many months late
}


def parse_fred(text: str) -> pd.Series:
    """fredgraph.csv: `observation_date,<ID>` rows; a missing value is '.' or empty."""
    df = pd.read_csv(io.StringIO(text))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna().sort_index().astype(float).rename(str(df.columns[1]))


def _http(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url), timeout=60) as r:
        return r.read().decode("utf-8")


def fetch_fred(sid: str, ttl_hours: float = 12, cache_dir: Path = FRED_CACHE,
               getter: Callable[[str], str] = _http) -> pd.Series:
    """One FRED series, cached as CSV. A stale cache is used when the network fails; no cache and no network raises."""
    f = cache_dir / f"fred-{sid}.csv"
    if f.exists() and time.time() - f.stat().st_mtime < ttl_hours * 3600:
        return parse_fred(f.read_text())
    err: Exception | None = None
    for attempt in range(3):
        try:
            text = getter(FRED_URL.format(sid=sid))
            s = parse_fred(text)
            if s.empty:
                raise DataError(f"FRED returned no rows for {sid}.")
            cache_dir.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
            return s
        except Exception as e:  # noqa: BLE001 - retry any network or parse failure, then fall back to the cache
            err = e
            time.sleep(1.5 * (attempt + 1))
    if f.exists():
        return parse_fred(f.read_text())
    raise DataError(f"FRED {sid} failed: {err}")


def known_on(s: pd.Series, index: pd.DatetimeIndex, lag_days: int) -> pd.Series:
    """The series as a trader saw it: the value dated d appears on d + lag_days; carry it forward onto `index`."""
    lagged = s.copy()
    lagged.index = lagged.index + pd.Timedelta(days=lag_days)
    both = lagged.reindex(lagged.index.union(index)).ffill()
    return both.reindex(index)


def change_days(s: pd.Series, days: int) -> pd.Series:
    """s now minus s `days` calendar days earlier (the last value on or before that day). Uses only the past."""
    prev = s.reindex(s.index - pd.Timedelta(days=days), method="ffill")
    return s - pd.Series(prev.to_numpy(), index=s.index)


def curve_slope(long_yield: pd.Series, short_yield: pd.Series) -> pd.Series:
    """Percentage points; 10y minus 3m is the Estrella and Mishkin (1998) spread, 10y minus 2y the desk favourite."""
    return long_yield - short_yield


def curve_inverted(slope: pd.Series) -> pd.Series:
    """True while the slope is below zero. NaN slope gives False."""
    return (slope < 0).fillna(False)


def resteepening(slope: pd.Series, lookback_days: int = 365) -> pd.Series:
    """True when the curve is no longer inverted but was inverted on some day in the last `lookback_days`."""
    inv = curve_inverted(slope).astype(float)
    was = inv.rolling(f"{lookback_days}D").max() > 0
    return was & ~(inv > 0) & slope.notna()


def above_average(s: pd.Series, rows: int = 100) -> pd.Series:
    """Trend flag: value above its own `rows`-row simple average (NaN until the window is full gives False)."""
    return (s > s.rolling(rows).mean()).fillna(False)


def net_liquidity(walcl: pd.Series, tga: pd.Series, rrp_bn: pd.Series) -> pd.Series:
    """Billions of dollars: Fed total assets (WALCL, millions) minus Treasury General Account (WTREGEN, millions)
    minus overnight reverse repo (RRPONTSYD, billions). Inputs must already be `known_on` one daily index.
    RRP is zero before its series starts (2003 data are tiny); a practitioner construct, not a published theory."""
    return (walcl - tga) / 1000 - rrp_bn.fillna(0)


def expanding_top(x: pd.Series, q: float = 0.8, min_periods: int = 250) -> pd.Series:
    """Causal 'top quintile' flag: x above the q-quantile of x's own history up to and including today."""
    cut = x.expanding(min_periods=min_periods).quantile(q)
    return (x > cut).fillna(False)


def policy_mid(upper: pd.Series, lower: pd.Series) -> pd.Series:
    """Midpoint of the Fed funds target range, in percent."""
    return (upper + lower) / 2


def funding_gap_bp(sofr: pd.Series, effr: pd.Series) -> pd.Series:
    """SOFR minus EFFR in basis points. Repo above fed funds means collateralised cash is scarce: funding strain."""
    return (sofr - effr) * 100


def priced_move(yield_1y: pd.Series, effr: pd.Series) -> pd.Series:
    """1-year Treasury bill yield minus EFFR, in points: what the bill market expects the policy rate to average over
    the next year against today. Negative = cuts priced. A proxy: bills carry their own spread to fed funds (roughly
    +-0.1 points), so moves under 0.25 points do not tell a cut from noise. Fed funds futures are not free to read."""
    return yield_1y - effr


SERIES = ("DGS10", "DGS2", "DGS3MO", "DFII10", "DTWEXBGS", "WALCL", "WTREGEN", "RRPONTSYD", "BAA10Y", "BAMLH0A0HYM2",
          "DFEDTARU", "DFEDTARL", "EFFR", "SOFR", "DGS1")


def snapshot(index: pd.DatetimeIndex | None = None, fetch: Callable[[str], pd.Series] = fetch_fred) -> dict:
    """Today's regime states for the desk bots. Each value uses only what was public on the last date of `index`."""
    idx = index if index is not None else pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=2600)
    k = {sid: known_on(fetch(sid), idx, LAG_DAYS[sid]) for sid in SERIES}
    slope_3m, slope_2y = curve_slope(k["DGS10"], k["DGS3MO"]), curve_slope(k["DGS10"], k["DGS2"])
    liq = net_liquidity(k["WALCL"], k["WTREGEN"], k["RRPONTSYD"])
    baa = k["BAA10Y"]

    def last(s: pd.Series) -> float | None:
        v = s.iloc[-1]
        return None if pd.isna(v) else round(float(v), 3)

    return {
        "asof": idx[-1].date().isoformat(),
        "slope_10y3m_pp": last(slope_3m), "inverted_10y3m": bool(curve_inverted(slope_3m).iloc[-1]),
        "resteepening_10y3m": bool(resteepening(slope_3m).iloc[-1]),
        "slope_10y2y_pp": last(slope_2y), "inverted_10y2y": bool(curve_inverted(slope_2y).iloc[-1]),
        "real10y_pct": last(k["DFII10"]), "real10y_chg_20d_pp": last(change_days(k["DFII10"], 28)),
        "dollar_above_100d": bool(above_average(k["DTWEXBGS"]).iloc[-1]),
        "net_liquidity_bn": last(liq), "net_liquidity_chg_13w_bn": last(change_days(liq, 91)),
        "baa_spread_pp": last(baa), "baa_spread_chg_20d_pp": last(change_days(baa, 28)),
        "hy_oas_pct": last(k["BAMLH0A0HYM2"]),
        "fed_target_lo_pct": last(k["DFEDTARL"]), "fed_target_hi_pct": last(k["DFEDTARU"]),
        "effr_pct": last(k["EFFR"]), "sofr_pct": last(k["SOFR"]),
        "sofr_minus_effr_bp": last(funding_gap_bp(k["SOFR"], k["EFFR"])),
        "priced_1y_move_pp": last(priced_move(k["DGS1"], k["EFFR"])),
    }



def board(fetch: Callable[[str], pd.Series] = fetch_fred, years: int = 3) -> dict:
    """Quant -> Macro: each regime series as a trader could see it (publication lag applied), weekly points for the
    last `years` years, the latest value, its change over 4 and 13 weeks and where it sits in the window (0 to 1)."""
    idx = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=2600)
    k = {sid: known_on(fetch(sid), idx, LAG_DAYS[sid]) for sid in SERIES}
    series = {
        "liquidity": net_liquidity(k["WALCL"], k["WTREGEN"], k["RRPONTSYD"]), "hy_oas": k["BAMLH0A0HYM2"],
        "baa": k["BAA10Y"], "real10y": k["DFII10"], "dollar": k["DTWEXBGS"],
        "slope_10y3m": curve_slope(k["DGS10"], k["DGS3MO"]), "slope_10y2y": curve_slope(k["DGS10"], k["DGS2"]),
        "policy": policy_mid(k["DFEDTARU"], k["DFEDTARL"]), "effr": k["EFFR"], "sofr": k["SOFR"],
        "funding_gap": funding_gap_bp(k["SOFR"], k["EFFR"]), "priced_1y": priced_move(k["DGS1"], k["EFFR"]),
    }
    items = []
    for key, full in series.items():
        s = full.dropna().iloc[-years * 252:]
        if len(s) < 60:
            continue
        last, lo, hi = float(s.iloc[-1]), float(s.min()), float(s.max())
        weekly = s.iloc[::-5].iloc[::-1]  # every fifth session, counted back from the latest so it is always included
        items.append({
            "key": key, "last": last, "lo": lo, "hi": hi, "pos": None if hi == lo else (last - lo) / (hi - lo),
            "chg_4w": float(change_days(s, 28).iloc[-1]), "chg_13w": float(change_days(s, 91).iloc[-1]),
            "series": [[int(t.timestamp()), round(float(v), 3)] for t, v in weekly.items()],
        })
    return {"asof": idx[-1].date().isoformat(), "items": items}
