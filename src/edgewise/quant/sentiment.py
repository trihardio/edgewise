"""Sentiment percentiles: where each risk gauge sits in its own history since 2007, 100 = most risk-on.

A research-report style panel (Goldman "percentile of sentiment indicators", Deutsche Bank realised-vol shock line)
rebuilt from free data Lemma already loads. The paid series (prime-broker exposure, CDS, EPFR flows, GS RAI) are
replaced by stand-ins, each row says which.

Rules that keep the numbers honest:
- percentile of a value = share of the history since 2007 (or the series' first date) at or below it, ties count half,
  computed from data KNOWN on that date only (`pct_at` never looks past `t`); no reading before 1 year and 24 readings;
- every series is indexed by the day a trader could first use it: daily closes the same day, FRED credit and
  breakevens +1 day (macro.LAG_DAYS), CFTC Tuesday positions +4 days (published Friday after the close), CPI and PPI
  +52 days (macro.LAG_DAYS['CPIAUCSL']: FRED dates a month on its 1st; the BLS release lands 5 to 7 weeks later,
  and on ALFRED release dates 28% of CPI releases came after day 45, up to 14 days late);
- orientation: 100 = most risk-on. VIX, realised vol, put/call, credit spreads, safe-haven positioning, inflation
  high -> LOW percentile. 10y breakeven high -> HIGH percentile: measured 2007-2026, its monthly change moves with the
  S&P 500 (corr +0.48) and its level with VIX (corr -0.44); it collapsed in 2008 and March 2020, so it behaves as a
  risk-appetite gauge, not as an inflation scare;
- the Average counts the sentiment rows only (inflation rows and the short-history HY row stay out).

CPI for October 2025 was never published (shutdown). Year-on-year and 3-month rates that need that month are NaN
(`monthly`), so until October 2026 passes the latest CPI reading is one month older than the latest release.
FRED shows today's revised CPI and PPI, not what was known then. The research script
scripts/research/round9/sentiment/ rebuilds them from ALFRED vintages for the evidence.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.quant import cot
from edgewise.quant.data import closes, get_json
from edgewise.quant.macro import LAG_DAYS, fetch_fred
from edgewise.quant.optionsflow import put_call_history

START = pd.Timestamp("2007-01-01")
MIN_DAYS, MIN_OBS = 365, 24
CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "quant" / "sentiment"
COT_TTL = 6 * 3600
LAG_COT, LAG_INFL = 4, LAG_DAYS["CPIAUCSL"]  # days after the observation date; PPI shares CPI's lag
SHOCK_SD, SHOCK_GAP, CHART_DAYS = 1.5, 21, 504


# ---- pure helpers ------------------------------------------------------------------------------------------------
def pct_rank(hist: np.ndarray) -> float:
    """Rank of the last value among `hist` (itself included), 0-100, ties count half."""
    x = hist[-1]
    return float((np.sum(hist < x) + 0.5 * np.sum(hist == x)) / len(hist) * 100)


def pct_at(known: pd.Series, sign: int, t: pd.Timestamp) -> float | None:
    """Oriented percentile of the latest value known on `t`, from the history known on `t` since START. None when thin."""
    h = known.loc[START:t].dropna()
    if len(h) < MIN_OBS or (t - h.index[0]).days < MIN_DAYS:
        return None
    p = pct_rank(h.to_numpy())
    return p if sign > 0 else 100 - p


def rv(close: pd.Series, window: int = 21) -> pd.Series:
    """Realised volatility: std of daily log returns over `window` sessions, annualised, in %. Backward-looking only."""
    return np.log(close).diff().rolling(window).std() * np.sqrt(252) * 100


def monthly(s: pd.Series) -> pd.Series:
    """On a full calendar grid of month starts: a month the agency never published (CPI October 2025, shutdown) is NaN, so
    shift(12) is always 12 calendar months and not 12 observations."""
    return s if s.empty else s.reindex(pd.date_range(s.index[0], s.index[-1], freq="MS"))


def yoy(s: pd.Series) -> pd.Series:
    m = monthly(s)
    return (m / m.shift(12) - 1) * 100


def core_accel(core: pd.Series) -> pd.Series:
    """Core CPI 3-month annualised rate minus its 12-month rate: above 0 = inflation accelerating."""
    m = monthly(core)
    return ((m / m.shift(3)) ** 4 - 1) * 100 - yoy(core)


def vol_shock(close: pd.Series) -> dict[str, Any]:
    """Deutsche Bank's shock line for any index: 21-day realised vol, its 252-day mean, line = mean + 1.5 x its 252-day sd.
    Episode start = first day above the line after at least 21 sessions with a valid line that were all below it."""
    r = rv(close)
    ma, sd = r.rolling(252).mean(), r.rolling(252).std()
    line = ma + SHOCK_SD * sd
    above = (r > line).fillna(False)
    valid = line.notna()
    quiet = (valid.rolling(SHOCK_GAP).sum().shift(1) == SHOCK_GAP) & (above.rolling(SHOCK_GAP).sum().shift(1) == 0)
    starts = r.index[above & quiet]
    ok = line.dropna()
    if ok.empty:
        return {"asof": None, "rv": None, "mean": None, "sd": None, "line": None, "above": False, "z": None,
                "episodes": [], "series": []}
    t = ok.index[-1]
    pts = pd.concat([r, ma, line], axis=1).dropna().iloc[-CHART_DAYS:]
    return {
        "asof": t.date().isoformat(), "rv": float(r[t]), "mean": float(ma[t]), "sd": float(sd[t]), "line": float(line[t]),
        "above": bool(above[t]), "z": float((r[t] - ma[t]) / sd[t]),
        "episodes": [d.date().isoformat() for d in starts],
        "series": [[int(d.timestamp()), round(float(a), 3), round(float(b), 3), round(float(c), 3)]
                   for d, (a, b, c) in zip(pts.index, pts.to_numpy(), strict=True)],
    }


# ---- loaders: each returns the raw series indexed by OBSERVATION date ---------------------------------------------------
def _cot_net(report: str, code: str, long_col: str, short_col: str) -> pd.Series:
    """Net position of one trader group as % of open interest, weekly from 2006 (the CFTC's Socrata, cached 6 hours)."""
    f = CACHE / f"cot-{report}-{code}-{long_col}.json"
    rows = None
    if f.exists() and time.time() - f.stat().st_mtime < COT_TTL:
        rows = json.loads(f.read_text())
    else:
        try:
            rows = get_json(cot.URL.format(cot.DATASET[report]), {
                "$select": f"cftc_contract_market_code,report_date_as_yyyy_mm_dd,open_interest_all,{long_col},{short_col}",
                "$where": f"cftc_contract_market_code='{code}' AND report_date_as_yyyy_mm_dd >= '2006-01-01'",
                "$order": "report_date_as_yyyy_mm_dd", "$limit": 50000})
            CACHE.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(rows))
        except Exception:
            if not f.exists():
                raise
            rows = json.loads(f.read_text())
    df = cot.parse(rows, ["open_interest_all", long_col, short_col])[code]
    return ((df[long_col] - df[short_col]) / df["open_interest_all"] * 100).dropna()


def _put_call() -> pd.Series:
    return put_call_history()["equity_pc"].dropna().rolling(10).mean().dropna()


def _fred(sid: str) -> pd.Series:
    return fetch_fred(sid)


def _ppi_minus_cpi() -> pd.Series:
    return (yoy(fetch_fred("PPIFIS")) - yoy(fetch_fred("CPIAUCSL"))).dropna()


@dataclass(frozen=True)
class Row:
    key: str
    name: str
    group: str
    stands_in_for: str
    unit: str
    sign: int  # +1: a high value is risk-on; -1: a high value is risk-off
    source: str
    load: Callable[[], pd.Series]
    lag: int = 0
    average: bool = True
    note: str = ""


_COT_SPX = ("tff", "13874A")
ROWS: tuple[Row, ...] = (
    Row("vix", "VIX", "Volatility", "Goldman implied-vol gauges", "index pts", -1, "Cboe via Yahoo ^VIX",
        lambda: closes("^VIX")),
    Row("rv21", "S&P 500 realised vol, 21 days", "Volatility", "Deutsche Bank realised vol (1m)", "% annualised", -1,
        "Yahoo ^GSPC closes", lambda: rv(closes("^GSPC")).dropna()),
    Row("putcall", "Equity put/call ratio, 10-day mean", "Options", "Goldman options sentiment", "ratio", -1,
        "Cboe daily volume (optionsflow.put_call_history)", _put_call),
    Row("hy_oas", "US high-yield spread", "Credit", "5y CDS (NVDA, credit stress)", "% pts", -1,
        "FRED BAMLH0A0HYM2", lambda: _fred("BAMLH0A0HYM2"), lag=LAG_DAYS["BAMLH0A0HYM2"], average=False,
        note="FRED keeps only the last 3 years of this ICE series: the percentile is 3-year, not since 2007. "
             "Shown, not averaged or tested."),
    Row("baa10y", "Baa corporate yield minus 10y Treasury", "Credit", "5y CDS (credit stress)", "% pts", -1,
        "FRED BAA10Y (Moody's, since 1986)", lambda: _fred("BAA10Y"), lag=LAG_DAYS["BAA10Y"]),
    Row("be10", "10y breakeven inflation", "Rates", "DTCC inflation swaps", "%", +1, "FRED T10YIE",
        lambda: _fred("T10YIE"), lag=1,
        note="High = risk-on: monthly change vs S&P 500 corr +0.48, level vs VIX corr -0.44 (2007-2026)."),
    Row("cot_spx_lev", "S&P 500 e-mini: leveraged funds net, % of open interest", "Positioning",
        "Morgan Stanley hedge-fund net exposure", "% of OI", +1, "CFTC TFF 13874A",
        lambda: _cot_net(*_COT_SPX, "lev_money_positions_long", "lev_money_positions_short"), lag=LAG_COT),
    Row("cot_spx_am", "S&P 500 e-mini: asset managers net, % of open interest", "Positioning",
        "Goldman / EPFR investor positioning", "% of OI", +1, "CFTC TFF 13874A",
        lambda: _cot_net(*_COT_SPX, "asset_mgr_positions_long", "asset_mgr_positions_short"), lag=LAG_COT),
    Row("cot_gold", "Gold: managed money net, % of open interest", "Safe haven", "Safe-haven demand", "% of OI", -1,
        "CFTC disaggregated 088691",
        lambda: _cot_net("disagg", "088691", "m_money_positions_long_all", "m_money_positions_short_all"), lag=LAG_COT),
    Row("cot_jpy", "Yen: leveraged funds net, % of open interest", "Safe haven", "Safe-haven demand", "% of OI", -1,
        "CFTC TFF 097741",
        lambda: _cot_net("tff", "097741", "lev_money_positions_long", "lev_money_positions_short"), lag=LAG_COT),
    Row("spx_12m", "S&P 500, 12-month return", "Momentum", "Equity momentum", "%", +1, "Yahoo ^GSPC closes",
        lambda: (closes("^GSPC") / closes("^GSPC").shift(252) - 1).dropna() * 100),
    Row("ihsg_12m", "IHSG, 12-month return", "Momentum", "Indonesian equity momentum", "%", +1, "Yahoo ^JKSE closes",
        lambda: (closes("^JKSE") / closes("^JKSE").shift(252) - 1).dropna() * 100),
    # inflation: cooling = risk-on, so a high reading is LOW. Monthly, lagged LAG_INFL (52) days.
    Row("cpi_yoy", "US CPI, year on year", "Inflation", "US CPI (BLS)", "% y/y", -1, "FRED CPIAUCSL",
        lambda: yoy(_fred("CPIAUCSL")).dropna(), lag=LAG_INFL, average=False, note="Cooling inflation = risk-on."),
    Row("core_accel", "Core CPI: 3-month annualised minus 12-month rate", "Inflation", "US core CPI (BLS)", "pp", -1,
        "FRED CPILFESL", lambda: core_accel(_fred("CPILFESL")).dropna(), lag=LAG_INFL, average=False,
        note="Above 0 = accelerating (risk-off), below 0 = cooling (risk-on)."),
    Row("ppi_fd_yoy", "US PPI final demand, year on year", "Inflation", "US PPI (BLS)", "% y/y", -1, "FRED PPIFIS (from 2009-11)",
        lambda: yoy(_fred("PPIFIS")).dropna(), lag=LAG_INFL, average=False, note="Cooling = risk-on."),
    Row("ppi_minus_cpi", "PPI final demand minus CPI, year on year", "Inflation", "Margin squeeze", "pp", -1,
        "FRED PPIFIS, CPIAUCSL", _ppi_minus_cpi, lag=LAG_INFL, average=False,
        note="Producer prices rising faster than consumer prices squeeze margins: high = risk-off."),
    Row("ppiaco_yoy", "US PPI all commodities, year on year", "Inflation", "US PPI (long history)", "% y/y", -1,
        "FRED PPIACO (since 1913)", lambda: yoy(_fred("PPIACO")).dropna(), lag=LAG_INFL, average=False,
        note="Stand-in with a long history; energy-heavy. Cooling = risk-on."),
)


def known(row: Row, raw: pd.Series | None = None) -> pd.Series:
    """The row's series indexed by the first day it could be used."""
    s = (row.load() if raw is None else raw).copy()
    s.index = s.index + pd.Timedelta(days=row.lag)
    return s[~s.index.duplicated(keep="last")].sort_index()


def percentiles(now: Any = None, rows: tuple[Row, ...] = ROWS) -> dict[str, Any]:
    """Every row's reading on `now` (default today) and its percentile now, a month and three months earlier."""
    now = pd.Timestamp(now or pd.Timestamp.today()).normalize()
    dates = {"pct_now": now, "pct_1m": now - pd.DateOffset(months=1), "pct_3m": now - pd.DateOffset(months=3)}
    out: list[dict[str, Any]] = []
    dropped: list[dict[str, str]] = []
    ks: dict[str, pd.Series] = {}
    for r in rows:
        try:
            raw = r.load()
            ks[r.key] = known(r, raw)
            used = raw.loc[: now - pd.Timedelta(days=r.lag)].dropna()
            if used.empty:
                raise ValueError("no observation known yet")
        except Exception as e:  # noqa: BLE001 - one dead source must not blank the panel
            dropped.append({"key": r.key, "name": r.name, "reason": f"{type(e).__name__}: {str(e)[:120]}"})
            ks.pop(r.key, None)
            continue
        h = ks[r.key].loc[START:now].dropna()
        out.append({
            "key": r.key, "name": r.name, "group": r.group, "stands_in_for": r.stands_in_for,
            "value": float(used.iloc[-1]), "unit": r.unit,
            **{k: _r(pct_at(ks[r.key], r.sign, t)) for k, t in dates.items()},
            "since": h.index[0].date().isoformat() if len(h) else None, "asof": used.index[-1].date().isoformat(),
            "source": r.source, "risk_on_when": "high" if r.sign > 0 else "low", "in_average": r.average, "note": r.note,
        })
    avg = {k: _r(_mean([pct_at(ks[r.key], r.sign, t) for r in rows if r.average and r.key in ks])) for k, t in dates.items()}
    members = [o for o in out if o["in_average"]]
    out.append({
        "key": "avg", "name": "Average", "group": "Average", "stands_in_for": "Goldman composite: mean of the percentiles",
        "value": avg["pct_now"], "unit": "percentile", **avg,
        "since": min((o["since"] for o in members if o["since"]), default=None),
        "asof": max((o["asof"] for o in members), default=None),
        "source": f"mean of {len(members)} rows", "risk_on_when": "high", "in_average": False,
        "note": "Sentiment rows only; inflation rows and the short-history HY row are left out.",
    })
    return {"asof": now.date().isoformat(), "start": START.date().isoformat(), "rows": out, "dropped": dropped}


def _mean(xs: list[float | None]) -> float | None:
    v = [x for x in xs if x is not None]
    return float(np.mean(v)) if v else None


def _r(x: float | None) -> float | None:
    return None if x is None else round(x, 1)
