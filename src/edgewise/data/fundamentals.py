"""Fundamentals for one IDX or US stock, free: Yahoo Finance via yfinance (statements as the company reported them,
with Yahoo's line names). Used by the bots through `python -m edgewise fundamentals SYMBOL` (tool data.fundamentals).

get(symbol) -> profile, valuation, profitability, the last 8 quarters and 4 years of the income statement (each with
its change against the same period a year earlier), the latest balance sheet, annual cash flow and the next earnings
date. For IDX this is the laporan keuangan (LK) as Yahoo carries it; check the IDX filing for anything decisive.
"""

from __future__ import annotations

import math
import time
from datetime import date, datetime
from typing import Any

import pandas as pd

from edgewise.data.market import CEX, DataError

INCOME = ["Total Revenue", "Net Interest Income", "Gross Profit", "Operating Income", "Pretax Income", "Net Income",
          "Net Income Common Stockholders", "Diluted EPS"]
BALANCE = ["Total Assets", "Total Liabilities Net Minority Interest", "Stockholders Equity", "Cash And Cash Equivalents",
           "Total Debt", "Net Loan", "Total Deposits"]
CASH = ["Operating Cash Flow", "Capital Expenditure", "Free Cash Flow"]
TTL = 6 * 3600  # statements change a few times a year
_cache: dict[str, tuple[float, dict[str, Any]]] = {}


def yahoo_ticker(symbol: str) -> str:
    prefix, _, ticker = symbol.upper().rpartition(":")
    if prefix in CEX or prefix in ("DEX", "SYNTH", "CSV"):
        raise DataError(f"{symbol}: fundamentals cover IDX and US stocks. For a coin, use tokenomics.")
    return f"{ticker}.JK" if prefix == "IDX" else ticker.replace(".", "-")


def _num(v: Any) -> float | None:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) or math.isinf(f) else f


def _pct(v: Any, scale: float = 100) -> float | None:
    f = _num(v)
    return None if f is None else round(f * scale, 2)


def _rows(df: pd.DataFrame | None, lines: list[str], periods: int, yoy_lag: int) -> list[dict[str, Any]]:
    """Newest period first: {period, line: value, ...} plus `<line> yoy %` against the period `yoy_lag` columns back."""
    if df is None or df.empty:
        return []
    have = [ln for ln in lines if ln in df.index]
    out = []
    for i, col in enumerate(list(df.columns)[:periods]):
        row: dict[str, Any] = {"period": str(pd.Timestamp(col).date())}
        for ln in have:
            v = _num(df.at[ln, col])
            row[ln] = v
            if yoy_lag and i + yoy_lag < len(df.columns):
                prev = _num(df.at[ln, df.columns[i + yoy_lag]])
                if v is not None and prev not in (None, 0):
                    row[f"{ln} yoy %"] = round((v - prev) / abs(prev) * 100, 1)
        out.append(row)
    return out


def _calendar(cal: Any) -> dict[str, Any]:
    cal = cal.to_dict() if hasattr(cal, "to_dict") else (cal or {})
    dates = cal.get("Earnings Date") or []

    def fmt(v: Any) -> Any:
        return str(v) if isinstance(v, (date, datetime)) else v

    return {"next_earnings": fmt(dates[0]) if dates else None,
            "eps_estimate_avg": _num(cal.get("Earnings Average")),
            "revenue_estimate_avg": _num(cal.get("Revenue Average")),
            "ex_dividend": fmt(cal.get("Ex-Dividend Date"))}


def get(symbol: str) -> dict[str, Any]:
    t = yahoo_ticker(symbol)
    hit = _cache.get(t)
    if hit and time.monotonic() - hit[0] < TTL:
        return hit[1]
    try:
        import yfinance as yf
    except ImportError as e:
        raise DataError("yfinance not installed: run `make setup`") from e
    tk = yf.Ticker(t)
    info = tk.info or {}
    if not info.get("longName") and not info.get("shortName"):
        raise DataError(f"Yahoo Finance has no company data for {t}")
    price = _num(info.get("currentPrice") or info.get("regularMarketPrice"))
    out = {
        "symbol": symbol, "yahoo": t,
        "source": "Yahoo Finance via yfinance (company reports, Yahoo's line names). Verify decisive numbers in the filing.",
        "as_of": str(date.today()),
        "profile": {"name": info.get("longName") or info.get("shortName"), "sector": info.get("sector"),
                    "industry": info.get("industry"), "currency": info.get("financialCurrency") or info.get("currency"),
                    "shares_outstanding": _num(info.get("sharesOutstanding"))},
        "price": {"last": price, "high_52w": _num(info.get("fiftyTwoWeekHigh")), "low_52w": _num(info.get("fiftyTwoWeekLow"))},
        "valuation": {"market_cap": _num(info.get("marketCap")), "pe_ttm": _num(info.get("trailingPE")),
                      "pe_forward": _num(info.get("forwardPE")), "pb": _num(info.get("priceToBook")),
                      "ev_ebitda": _num(info.get("enterpriseToEbitda")), "eps_ttm": _num(info.get("trailingEps")),
                      "book_value_per_share": _num(info.get("bookValue")),
                      "dividend_yield_ttm_pct": _pct(info.get("trailingAnnualDividendYield")),
                      "payout_ratio_pct": _pct(info.get("payoutRatio"))},
        "profitability": {"roe_pct": _pct(info.get("returnOnEquity")), "roa_pct": _pct(info.get("returnOnAssets")),
                          "net_margin_pct": _pct(info.get("profitMargins")),
                          "operating_margin_pct": _pct(info.get("operatingMargins")),
                          "revenue_growth_yoy_pct": _pct(info.get("revenueGrowth")),
                          "earnings_growth_yoy_pct": _pct(info.get("earningsGrowth"))},
        "income_quarterly": _rows(tk.quarterly_income_stmt, INCOME, 8, 4),
        "income_annual": _rows(tk.income_stmt, INCOME, 4, 1),
        "balance_latest": (_rows(tk.quarterly_balance_sheet, BALANCE, 1, 0) or [None])[0],
        "cash_flow_annual": _rows(tk.cashflow, CASH, 4, 0),
        "calendar": _calendar(tk.calendar),
    }
    _cache[t] = (time.monotonic(), out)
    return out
