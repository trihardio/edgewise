"""Commitments of Traders, from the CFTC's public reporting site (Socrata, no key). Futures only, weekly.

Three reports: Legacy (non-commercials, commercials, non-reportables) for every market; Traders in Financial
Futures for financial markets; Disaggregated for commodities. The CFTC counts positions each Tuesday and
publishes them on Friday.

COT index = where the latest net position sits in its own range over a lookback window, 0 (most short) to 100
(most long). Net = long - short; spread positions are left out.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pandas as pd

from edgewise.data.market import DataError
from edgewise.quant.data import get_json

URL = "https://publicreporting.cftc.gov/resource/{}.json"
DATASET = {"legacy": "6dca-aqww", "tff": "gpe5-46if", "disagg": "72hh-3qpy"}
# key, label, CFTC contract market code, second report. Codes checked against the 2026-11-17 report.
MARKETS: tuple[tuple[str, str, str, str], ...] = (
    ("NQ", "Nasdaq 100", "209742", "tff"), ("ES", "S&P 500", "13874A", "tff"), ("RTY", "Russell 2000", "239742", "tff"),
    ("XAU", "Gold", "088691", "disagg"), ("XAG", "Silver", "084691", "disagg"), ("WTI", "WTI crude", "067651", "disagg"),
    ("EUR", "Euro", "099741", "tff"), ("GBP", "Pound", "096742", "tff"), ("JPY", "Yen", "097741", "tff"),
    ("DXY", "Dollar index", "098662", "tff"), ("BTC", "Bitcoin", "133741", "tff"),
)
# report → (key, label, who they are, long column, short column)
GROUPS: dict[str, tuple[tuple[str, str, str, str, str], ...]] = {
    "legacy": (
        ("noncomm", "Non-commercials", "Large speculators: funds and trend followers",
         "noncomm_positions_long_all", "noncomm_positions_short_all"),
        ("comm", "Commercials", "Hedgers; usually positioned against the trend",
         "comm_positions_long_all", "comm_positions_short_all"),
        ("nonrept", "Non-reportables", "Small traders below the reporting threshold",
         "nonrept_positions_long_all", "nonrept_positions_short_all")),
    "tff": (
        ("dealer", "Dealers", "Banks and dealers; usually the other side of client flow",
         "dealer_positions_long_all", "dealer_positions_short_all"),
        ("asset_mgr", "Asset managers", "Pension funds, insurers and mutual funds",
         "asset_mgr_positions_long", "asset_mgr_positions_short"),
        ("lev_money", "Leveraged funds", "Hedge funds and CTAs",
         "lev_money_positions_long", "lev_money_positions_short"),
        ("other_rept", "Other reportables", "Other large traders",
         "other_rept_positions_long", "other_rept_positions_short"),
        ("nonrept", "Non-reportables", "Small traders below the reporting threshold",
         "nonrept_positions_long_all", "nonrept_positions_short_all")),
    "disagg": (
        ("prod_merc", "Producers and merchants", "Firms that make, process or use the commodity",
         "prod_merc_positions_long", "prod_merc_positions_short"),
        ("swap", "Swap dealers", "Dealers hedging swap books",
         "swap_positions_long_all", "swap__positions_short_all"),  # the double underscore is the CFTC's
        ("m_money", "Managed money", "Hedge funds and CTAs",
         "m_money_positions_long_all", "m_money_positions_short_all"),
        ("other_rept", "Other reportables", "Other large traders",
         "other_rept_positions_long", "other_rept_positions_short"),
        ("nonrept", "Non-reportables", "Small traders below the reporting threshold",
         "nonrept_positions_long_all", "nonrept_positions_short_all")),
}
REPORT_NAME = {"legacy": "Legacy", "tff": "Traders in Financial Futures", "disagg": "Disaggregated"}
WEEKS_3Y, WEEKS_6M = 156, 26


def market(key: str) -> tuple[str, str, str, str]:
    for m in MARKETS:
        if m[0] == key.upper():
            return m
    raise DataError(f"Unknown COT market '{key[:20]}'. Known: {', '.join(m[0] for m in MARKETS)}.")


def frames(report: str, codes: list[str], today: date | None = None) -> dict[str, pd.DataFrame]:
    """Three years of weekly rows per contract code, oldest first, numeric columns as floats."""
    since = (today or date.today()) - timedelta(weeks=WEEKS_3Y + 4)
    cols = ["open_interest_all", *(c for g in GROUPS[report] for c in g[3:])]
    rows = get_json(URL.format(DATASET[report]), {
        "$select": ",".join(["cftc_contract_market_code", "report_date_as_yyyy_mm_dd", *cols]),
        "$where": f"cftc_contract_market_code in({','.join(repr(c) for c in codes)}) "
                  f"AND report_date_as_yyyy_mm_dd >= '{since.isoformat()}'",
        "$order": "report_date_as_yyyy_mm_dd", "$limit": 50000})
    return parse(rows, cols)


def parse(rows: list[dict[str, Any]], cols: list[str]) -> dict[str, pd.DataFrame]:
    if not rows:
        raise DataError("The CFTC returned no Commitments of Traders rows.")
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["report_date_as_yyyy_mm_dd"]).dt.normalize()
    df[cols] = df[cols].apply(pd.to_numeric, errors="coerce").astype(float)
    return {code: g.drop_duplicates("date", keep="last").set_index("date").sort_index()[cols]
            for code, g in df.groupby("cftc_contract_market_code")}


def cot_index(net: pd.Series, weeks: int) -> float | None:
    w = net.dropna().iloc[-weeks:]
    if len(w) < 2 or w.max() == w.min():
        return None
    return float((w.iloc[-1] - w.min()) / (w.max() - w.min()) * 100)


def group_stats(df: pd.DataFrame, long_col: str, short_col: str) -> dict[str, Any]:
    long_, short = df[long_col], df[short_col]
    net, oi = long_ - short, float(df["open_interest_all"].iloc[-1])
    gross = float(long_.iloc[-1] + short.iloc[-1])
    return {
        "long": float(long_.iloc[-1]), "short": float(short.iloc[-1]), "net": float(net.iloc[-1]),
        "net_chg": float(net.iloc[-1] - net.iloc[-2]) if len(net) > 1 else None,  # against the report before
        "pct_long": float(long_.iloc[-1] / gross * 100) if gross else None,
        "net_pct_oi": float(net.iloc[-1] / oi * 100) if oi else None,
        "index_6m": cot_index(net, WEEKS_6M), "index_3y": cot_index(net, WEEKS_3Y),
    }


def summary(legacy: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Speculators (non-commercials) in every market: the overview's bar chart."""
    _, _, _, long_col, short_col = GROUPS["legacy"][0]
    out = []
    for key, label, code, _ in MARKETS:
        if (df := legacy.get(code)) is not None and len(df) > 1:
            out.append({"key": key, "label": label, "asof": df.index[-1].date().isoformat(), "weeks": len(df),
                        **group_stats(df, long_col, short_col)})
    if not out:
        raise DataError("The CFTC returned no rows for the tracked markets.")
    return {"asof": max(m["asof"] for m in out), "markets": out}


def detail(key: str, legacy: pd.DataFrame, second: pd.DataFrame | None) -> dict[str, Any]:
    m_key, label, _, report2 = market(key)

    def table(report: str, df: pd.DataFrame) -> dict[str, Any]:
        return {"report": report, "name": REPORT_NAME[report], "asof": df.index[-1].date().isoformat(),
                "open_interest": float(df["open_interest_all"].iloc[-1]),
                "groups": [{"key": k, "label": lb, "who": who, **group_stats(df, lc, sc)}
                           for k, lb, who, lc, sc in GROUPS[report]]}

    hist = legacy.iloc[-WEEKS_3Y:]
    return {
        "key": m_key, "label": label, "weeks": len(hist),
        "reports": [table("legacy", legacy), *([table(report2, second)] if second is not None and len(second) > 1 else [])],
        "history": {"dates": [d.date().isoformat() for d in hist.index],
                    "series": [{"key": k, "label": lb, "net": (hist[lc] - hist[sc]).round(0).tolist()}
                               for k, lb, _, lc, sc in GROUPS["legacy"]]},
    }
