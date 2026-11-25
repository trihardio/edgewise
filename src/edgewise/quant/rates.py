"""US Treasury par yield curves (nominal and real), from the Treasury's own daily CSV, plus volatility indices
from Yahoo. FRED is not used: it refuses scripted requests without an API key, so there are no credit spreads here."""

from __future__ import annotations

import io
from datetime import date
from typing import Any

import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import closes, get

TSY = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/"
       "{year}/all?type={kind}&field_tdr_date_value={year}&page&_format=csv")
NOMINAL, REAL = "daily_treasury_yield_curve", "daily_treasury_real_yield_curve"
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


def fetch(kind: str, years: int = 3, today: date | None = None) -> pd.DataFrame:
    cur = (today or date.today()).year
    parts = [parse(get(TSY.format(year=y, kind=kind)).decode("utf-8")) for y in range(cur - years + 1, cur + 1)]
    df = pd.concat([p for p in parts if len(p)]).sort_index()
    if df.empty:
        raise DataError("The US Treasury returned no yield curve rows.")
    return df[~df.index.duplicated(keep="last")]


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


def build() -> dict[str, Any]:
    nominal, real = fetch(NOMINAL), fetch(REAL)
    return {"asof": nominal.index[-1].date().isoformat(), "curve": surface(nominal), "stats": curve_stats(nominal),
            "table": table(nominal, real)}
