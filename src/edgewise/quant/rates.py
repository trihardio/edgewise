"""US Treasury par yield curves (nominal and real), from the Treasury's own daily CSV, plus volatility indices
from Yahoo. FRED is not used: it refuses scripted requests without an API key, so there are no credit spreads here."""

from __future__ import annotations

import io
import json
import uuid
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import closes, get

_BASE = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
# The Treasury retired its old per-year CSV route (it answers 404 now) and serves the files from an archive folder.
# Both are tried, new first, so the next move of the files degrades to a fallback instead of a dead panel.
TSY = (_BASE + "daily-treasury-rate-archives/{slug}-{year}.csv",
       _BASE + "daily-treasury-rates.csv/{year}/all?type={kind}&field_tdr_date_value={year}&page&_format=csv")
NOMINAL = ("par-yield-curve-rates", "daily_treasury_yield_curve")  # (archive file name, legacy type)
REAL = ("par-real-yield-curve-rates", "daily_treasury_real_yield_curve")
MAX_AGE_DAYS = 10  # the Treasury publishes every business day; older than this means a route serves stale files
CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "quant" / "rates.json"  # git-ignored
# Treasury column → label. The 1.5-month, 2-month and 4-month points are newer and are left out.
MATURITIES = (("1 Mo", "1M"), ("3 Mo", "3M"), ("6 Mo", "6M"), ("1 Yr", "1Y"), ("2 Yr", "2Y"), ("3 Yr", "3Y"),
              ("5 Yr", "5Y"), ("7 Yr", "7Y"), ("10 Yr", "10Y"), ("20 Yr", "20Y"), ("30 Yr", "30Y"))
VOL = (("vix", "VIX", "^VIX", "S&P 500 implied volatility, 30 days"),
       ("vix3m", "VIX 3-month", "^VIX3M", "S&P 500 implied volatility, 3 months"),
       ("vvix", "VVIX", "^VVIX", "Volatility of the VIX"),
       ("move", "MOVE", "^MOVE", "Treasury implied volatility"),
       ("skew", "SKEW", "^SKEW", "Price of S&P 500 tail protection"))


def parse(text: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(text))
    df["Date"] = pd.to_datetime(df["Date"], format="%m/%d/%Y")
    return df.set_index("Date").sort_index().apply(pd.to_numeric, errors="coerce")


def _year(src: tuple[str, str], year: int) -> pd.DataFrame:
    """One year of rows from the first route that answers with data."""
    err: Exception | None = None
    for url in TSY:
        try:
            df = parse(get(url.format(slug=src[0], kind=src[1], year=year)).decode("utf-8"))
        except Exception as e:  # noqa: BLE001  a 404, a timeout or a changed layout all deserve the next route
            err = e
            continue
        if len(df):
            return df
    raise DataError(f"The US Treasury yield curve file for {year} did not load on any of its {len(TSY)} routes"
                    f" ({type(err).__name__ if err else 'no rows'}).") from err


def fetch(src: tuple[str, str], years: int = 3, today: date | None = None) -> pd.DataFrame:
    today = today or date.today()
    parts: list[pd.DataFrame] = []
    for y in range(today.year - years + 1, today.year + 1):
        try:
            parts.append(_year(src, y))
        except DataError:
            # a missing past year would leave a hole in the curve history; the current year can be absent or empty in
            # early January, until the first rate is published, so the data before it carries on
            if y < today.year or not parts:
                raise
    df = pd.concat(parts).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    late = (pd.Timestamp(today) - df.index[-1]).days
    if late > MAX_AGE_DAYS:
        raise DataError(f"The US Treasury yield curve ends {df.index[-1].date()}, {late} days ago.")
    return df


def surface(nominal: pd.DataFrame, weeks: int = 104) -> dict[str, Any]:
    """The curve at each week's last trading day: rows are weeks (oldest first), columns are maturities."""
    cols = [c for c, _ in MATURITIES if c in nominal.columns]
    full = nominal[cols].dropna(how="any")
    wk = full.groupby(full.index.to_period("W-FRI")).tail(1).iloc[-weeks:]  # dated by the real trading day
    return {"dates": [d.date().isoformat() for d in wk.index], "maturities": [lb for c, lb in MATURITIES if c in cols],
            "z": wk.round(2).to_numpy().tolist()}


def stat(key: str, label: str, s: pd.Series, unit: str, note: str = "") -> dict[str, Any] | None:
    """Last value, change over a calendar month, and where the last value sits in its one-year range."""
    s = s.dropna()
    if len(s) < 2:
        return None
    t, last = s.index[-1], float(s.iloc[-1])
    month_ago, year = s.asof(t - pd.DateOffset(months=1)), s[s.index >= t - pd.DateOffset(years=1)]
    lo, hi = float(year.min()), float(year.max())
    return {"key": key, "label": label, "unit": unit, "note": note, "asof": t.date().isoformat(), "last": last,
            "chg_1m": None if pd.isna(month_ago) else float(last - month_ago), "lo": lo, "hi": hi,
            "pos": None if hi == lo else (last - lo) / (hi - lo)}


def table(nominal: pd.DataFrame, real: pd.DataFrame) -> list[dict[str, Any]]:
    rows: list[dict[str, Any] | None] = []
    for key, label, yahoo, note in VOL:
        try:
            rows.append(stat(key, label, closes(yahoo), "pts", note))
        except Exception:  # noqa: BLE001, S112 - one missing index must not blank the table
            continue
    y2, y10, m3 = nominal["2 Yr"], nominal["10 Yr"], nominal["3 Mo"]
    r10 = real["10 YR"].reindex(nominal.index)
    rows += [stat("us2y", "US 2-year", y2, "%"), stat("us10y", "US 10-year", y10, "%"),
             stat("us30y", "US 30-year", nominal["30 Yr"], "%"),
             stat("2s10s", "10y − 2y", y10 - y2, "pp", "Negative means the curve is inverted"),
             stat("3m10s", "10y − 3m", y10 - m3, "pp", "Negative means the curve is inverted"),
             stat("real10", "10y real yield", real["10 YR"], "%", "Yield on 10-year inflation-protected Treasuries"),
             stat("be10", "10y breakeven", y10 - r10, "pp", "Nominal minus real: the inflation the market prices in")]
    return [r for r in rows if r]


def curve_stats(nominal: pd.DataFrame) -> list[dict[str, Any]]:
    """Headline maturities with their change over one year, in basis points."""
    t = nominal.index[-1]
    ago = nominal.loc[:t - pd.DateOffset(years=1)]
    out = []
    for col, label in (("3 Mo", "3M"), ("2 Yr", "2Y"), ("10 Yr", "10Y"), ("30 Yr", "30Y")):
        last = float(nominal[col].iloc[-1])
        prev = float(ago[col].dropna().iloc[-1]) if len(ago) and ago[col].notna().any() else None
        out.append({"label": label, "last": last, "chg_1y_bp": None if prev is None else round((last - prev) * 100)})
    return out


def _save(out: dict[str, Any]) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE.with_name(f".{uuid.uuid4().hex}.tmp")  # readers never see a half-written file
    tmp.write_text(json.dumps(out, allow_nan=False), encoding="utf-8")
    tmp.replace(CACHE)


def _saved() -> dict[str, Any] | None:
    try:
        return {**json.loads(CACHE.read_text(encoding="utf-8")), "live": False}
    except (OSError, ValueError):
        return None


def build() -> dict[str, Any]:
    try:
        nominal, real = fetch(NOMINAL), fetch(REAL)
        out = {"live": True, "asof": nominal.index[-1].date().isoformat(), "curve": surface(nominal),
               "stats": curve_stats(nominal), "table": table(nominal, real)}
    except (DataError, KeyError):  # KeyError: the Treasury renamed a maturity column
        saved = _saved()  # a daily curve a few days old, marked `live: False`, beats an empty panel
        if saved is None:
            raise
        return saved
    _save(out)
    return out
