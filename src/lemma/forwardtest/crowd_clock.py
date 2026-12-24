"""Crowd Clock on paper (round 21, etf_flows lab): hold the Nasdaq and the S&P while small investors leave leveraged index funds.

A copy of the reviewer's rebuild in its repaired form, index funds only (tests/test_crowd_clock.py checks it against the reviewer's
weights). The rule, on ProShares' own daily file of price and assets a fund:
- New money of a fund = its assets less yesterday's assets grown by the fund's return. The crowd's flow = new money x leverage over
  yesterday's assets x |leverage|, for all 25 index funds, the Nasdaq five and the S&P five.
- A version adds up 5 to 40 days of one flow and compares that with its last 500 days: much lower than usual holds the most,
  much higher the least. Some versions average their position over 5 days.
- 1,152 versions, half for QQQ and half for SPY. Each January the 115 with the best past Sharpe are held in equal parts for a year.
  The picks for 2026 and 2027 are in the config, made with the reviewer's procedure (2027 on prices to 2026-12-21).

The test borrows when the exposure passes 100%. A cash account cannot, so the part above comes from 3x funds (TQQQ, UPRO) at the
same exposure. On real prices 2011 to 2026 that costs about half a percent a year: 15.9%, Sharpe 0.97, worst fall 25.4%.

The reviewer: plan on about 4% a year beyond the market, not 6%. 2019, 2020 and 2023 carry most of it.
"""

from __future__ import annotations

import io
import json
import logging
import time
import urllib.request
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb

log = logging.getLogger(__name__)
FUNDS = {"spx": {"SSO": 2, "SH": -1, "SDS": -2, "UPRO": 3, "SPXU": -3},
         "ndx": {"QLD": 2, "PSQ": -1, "QID": -2, "TQQQ": 3, "SQQQ": -3},
         "dow": {"DDM": 2, "DOG": -1, "DXD": -2, "UDOW": 3, "SDOW": -3},
         "small": {"UWM": 2, "RWM": -1, "TWM": -2, "URTY": 3, "SRTY": -3},
         "mid": {"MVV": 2, "MYY": -1, "MZZ": -2, "UMDD": 3, "SMDD": -3}}
ALL = {s: x for family in FUNDS.values() for s, x in family.items()}
GROUPS = {"index": ALL, "ndx": FUNDS["ndx"], "spx": FUNDS["spx"]}
WHAT = {"QQQ": "Nasdaq 100", "SPY": "S&P 500", "TQQQ": "3x Nasdaq 100, for the part above 100%", "UPRO": "3x S&P 500, for the part above 100%",
        "BIL": "Treasury bills, money not in use"}
URL = "https://accounts.profunds.com/etfdata/ByFund/{}-historical_nav.csv"  # the per-fund cuts of historical_nav.csv: 10 MB, not 51
PICKS = bot.ROOT / "config/round21/crowd_clock.json"
CACHE = bot.ROOT / "data/cache/crowd_clock"
WINDOW, LEAST = 500, 120
NEED = WINDOW + 40 + 5  # sessions the longest version looks back


# ── the rule, from closed days only ──
def flows(nav: pd.DataFrame, aum: pd.DataFrame) -> pd.DataFrame:
    """The crowd's new money a day by fund group, as a share of the leveraged money already there."""
    before = aum.shift(1)
    new = aum - before * nav / nav.shift(1)
    out = {}
    for g, funds in GROUPS.items():
        lev = pd.Series(funds, dtype=float)
        n = new[lev.index]
        out[g] = (n * lev).sum(axis=1, min_count=1) / (before[lev.index].where(n.notna()) * lev.abs()).sum(axis=1, min_count=1)
    return pd.DataFrame(out)


def exposure(flow: pd.DataFrame, versions: list[list[Any]]) -> pd.DataFrame:
    """The average position of the versions in QQQ and SPY after each day's count, 1 = all the money."""
    out = pd.DataFrame(0.0, flow.index, ["QQQ", "SPY"])
    for fund, group, span, limit, (low, mid, high), smooth in versions:
        x = flow[group].rolling(span, min_periods=span // 2).sum()
        past = x.rolling(WINDOW, min_periods=LEAST)
        z = (x - past.mean()) / past.std()
        e = pd.Series(np.select([z < -limit, z > limit], [low, high], mid), z.index, dtype=float).where(z.notna())
        out[fund] += (e.rolling(smooth).mean() if smooth > 1 else e) / len(versions)
    return out


def picks(year: int) -> list[list[Any]]:
    got = json.loads(PICKS.read_text(encoding="utf-8"))["picks"].get(str(year))
    if not got:
        raise RuntimeError(f"no versions picked for {year}: make the January pick and add it to config/round21/{PICKS.name}")
    return got


def weights(q: float, s: float) -> dict[str, float]:
    """Exposure to QQQ and SPY as shares of a cash account: above 100% just enough of it moves to the 3x funds."""
    total = q + s
    three = max(0.0, (total - 1) / 2) / total if total else 0.0
    return {"QQQ": q * (1 - 3 * three), "SPY": s * (1 - 3 * three), "TQQQ": q * three, "UPRO": s * three, "BIL": max(0.0, 1 - total)}


# ── live data ──
def _get(fund: str) -> tuple[pd.DataFrame, datetime]:
    """One fund's history and the time ProShares wrote the file."""
    req = urllib.request.Request(URL.format(fund), headers={"User-Agent": "paper-research-reader"})
    with urllib.request.urlopen(req, timeout=30) as r:
        text, written = r.read().decode("utf-8"), parsedate_to_datetime(r.headers["Last-Modified"])
    d = pd.read_csv(io.StringIO(text), usecols=["Date", "Ticker", "NAV", "Assets Under Management"])
    d.columns = ["day", "fund", "nav", "aum"]
    d["day"] = pd.to_datetime(d["day"], format="%m/%d/%Y").astype("datetime64[ns]")
    if set(d["fund"]) != {fund}:
        raise RuntimeError(f"the {fund} file holds other funds")
    return d[(d["nav"] > 0) & (d["aum"] > 0)].drop_duplicates("day"), written


def history(session: pd.Timestamp) -> pd.DataFrame:
    """Price and assets of the 25 funds up to `session`, read once a day. ProShares writes the files in the evening, seen from 19:54 to
    21:50 New York; the first fund is asked alone, so an evening when they are late costs one request."""
    file = CACHE / "history.parquet"
    old = pd.read_parquet(file) if file.exists() else None
    if old is not None and old.loc[old["day"] == session, "fund"].nunique() == len(ALL):
        return old[old["day"] <= session]
    ny = sb.VENUE["us"]["tz"]
    closed = datetime.combine(session.date(), sb.closing("us", session.date()), ny)
    parts, day = [], []
    for fund in sorted(ALL, key=lambda s: s != "TQQQ"):
        if parts:
            time.sleep(0.5)
        d, written = _get(fund)
        row = d[d["day"] == session]
        if row.empty or written < closed:
            raise RuntimeError(f"ProShares has no {session.date()} row for {fund} yet")
        parts.append(d[(d["day"] <= session) & (d["day"] > session - pd.Timedelta(days=1100))])
        day.append(row.assign(written=written.astimezone(ny).isoformat(), read=datetime.now(UTC).isoformat(timespec="seconds")))
    new = pd.concat(parts, ignore_index=True)
    if old is not None:
        past = old[(old["day"] >= new["day"].min()) & (old["day"] <= session)].merge(new, on=["day", "fund"], how="left", suffixes=("_old", ""))
        if gone := int(past["aum"].isna().sum()):
            raise RuntimeError(f"{gone} past rows are missing from ProShares' new files")
        # assets, not prices: a split rescales the old prices
        if moved := int(((past["aum"] / past["aum_old"] - 1).abs() > 1e-4).sum()):
            log.warning("ProShares changed the assets of %d past rows", moved)
    CACHE.mkdir(parents=True, exist_ok=True)
    pd.concat(day).to_csv(CACHE / f"{session.date()}.csv", index=False)
    if old is None or old["day"].max() < session:
        new.to_parquet(file)
    return new


def sessions(session: pd.Timestamp) -> pd.DatetimeIndex:
    """New York's trading days from the bars of SPY, as in the test: they know the one-off closures."""
    bars = sb.yahoo(["SPY"], session - pd.Timedelta(days=1000))
    days = bars["SPY"].loc[:session].index if "SPY" in bars else pd.DatetimeIndex([])
    if session not in days or len(days) < NEED:
        raise RuntimeError(f"no {session.date()} bar for SPY, or too few before it")
    return days


@lru_cache(maxsize=1)
def target(session: pd.Timestamp, year: int) -> dict[str, float]:
    """Shares of the account to hold after the count of `session`, by the versions picked for `year`."""
    versions, rows = picks(year), history(session)
    nav, aum = (rows.pivot(index="day", columns="fund", values=k) for k in ("nav", "aum"))
    flow = flows(nav, aum).reindex(sessions(session))
    if flow.iloc[-1].isna().any() or flow.iloc[-NEED:].isna().any(axis=1).sum() > 5:
        raise RuntimeError("too many days without a count of the crowd's money")
    return weights(*exposure(flow, versions).iloc[-1])


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    """Orders for the next open. The year is the one the orders fill in: the last evening of December already uses the new pick."""
    fills = datetime.fromtimestamp(sb.next_open(BOOK, session), sb.VENUE["us"]["tz"])
    return [{"sym": s, "at": "open", "to": round(float(w), 5), "why": f"{WHAT[s]}, target {w:.0%}"}
            for s, w in target(session, fills.year).items() if w > 1e-9 or s in ledger["positions"]]


BOOK = sb.Book(rule="crowd-clock", file="crowd_clock.json", venue="us", tier="WIN", equity0=100_000.0, ready=6.0, decide=decide,
               halt_pct=32,  # 1.25 x 25.2
               tested={"year_pct": 16.5, "sharpe": 1.01, "max_drawdown_pct": 25.2, "window": "2011 to 2026-12-18"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
