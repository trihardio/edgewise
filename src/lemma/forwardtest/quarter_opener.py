"""Quarter Opener: ten Jakarta stocks held for the first 15 sessions of every quarter, cash in between (round 20, lab idx_ownership).

The rule is the reviewer's rebuild, `scripts/research/round20/review_idx_ownership/core.py`, copied and not changed
(tests/test_quarter_opener.py plays a quarter of his again). Decided at the close of the last session of a quarter:
- Stocks that traded that day and turn over Rp 5bn a day or more (20-session median).
- Score: the rank of the share of the company held by foreign custodian banks (KSEI's month-end file, `Foreign IB`, over listed shares)
  plus the mean rank of the 60-, 120- and 240-session total return. The ten best, 10% of the account each, at most 5% of the median turnover.
- Bought in the first session of the quarter, sold 15 sessions later. No stop, no market filter. A stock locked at its limit is skipped.
Each January the review's own table of 24 versions picks the version; 2027's pick is this one, as it was for 2022 to 2026.

Fills: the true average price of the day, turnover over volume from the exchange's own summary, plus a tick. That is what the review
tested (16.4% a year; the lab called the closing price an average, 14.4%). An order spread over the session gets about this price.
`bars` puts that average where the paper account looks for an opening price, so its price-limit locks, lots, ticks and fees apply.

The exchange closes on 31 December as well as on 1 January. An evening missed at the turn of a quarter, or a holiday not known here,
means buying one session late (12.3% a year in the review); two late made 4.0%, so then the quarter is left out.
`config/round20/quarter_opener.json` keeps KSEI's November 2026 file for the first trade: its site is slow, and that trade cannot wait.
"""

from __future__ import annotations

import io
import json
import logging
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.brief import data
from lemma.forwardtest import idx_panel
from lemma.forwardtest import stock_book as sb

log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
SEED: dict[str, dict[str, float]] = json.loads((ROOT / "config/round20/quarter_opener.json").read_text(encoding="utf-8"))["foreign_banks"]
CACHE = idx_panel.CACHE.parent / "quarter_opener"
KSEI = "https://web.ksei.co.id/Download/BalanceposEfek{:%Y%m%d}.zip"
NAMES, HOLD, WINS = 10, 15, (60, 120, 240)
MIN_VALUE, ADV = 5e9, 0.05
FIELDS = ["prev", "high", "low", "close", "volume", "value", "listed"]
RAW = dict(zip(FIELDS, ("Previous", "High", "Low", "Close", "Volume", "Value", "ListedShares"), strict=True))


# ── the calendar ──
def next_session(day: pd.Timestamp) -> pd.Timestamp:
    """The next weekday that is not New Year's Eve or New Year's Day. Other holidays are not known here."""
    day += pd.Timedelta(days=1)
    while day.weekday() >= 5 or (day.month, day.day) in ((12, 31), (1, 1)):
        day += pd.Timedelta(days=1)
    return day


def quarter(day: pd.Timestamp) -> pd.Period:
    return day.to_period("Q")


# ── public data ──
def official(days: pd.DatetimeIndex) -> dict[str, pd.DataFrame]:
    """The exchange's own daily summary, days x Yahoo tickers: reference price, high, low, close, shares, rupiah and listed shares."""
    x = pd.read_parquet(data.CACHE / "idx_official.parquet", columns=["date", "code", *FIELDS],
                        filters=[("date", ">=", days[0]), ("date", "<=", days[-1])])
    x["date"] = pd.DatetimeIndex(x["date"]).as_unit("ns")
    late = days.difference(x["date"].unique())
    if len(late) > 10:
        raise RuntimeError(f"the exchange file misses {len(late)} sessions: run the daily brief's update")
    for d in late:  # the brief has not stored them yet; it owns the file, so they stay in memory
        rows = [{"date": d, "code": r["StockCode"]} | {k: r[v] for k, v in RAW.items()} for r in data._official("GetStockSummary", d)]
        if not rows:
            raise RuntimeError(f"the exchange's summary of {d.date()} is not out yet")
        x = pd.concat([x, pd.DataFrame(rows, columns=x.columns)], ignore_index=True)
        time.sleep(1)
    x = x[x["code"].str.len() == 4].drop_duplicates(["date", "code"], keep="last")  # longer codes are rights and warrants
    return {k: x.pivot(index="date", columns="code", values=k).astype(float).add_suffix(".JK").reindex(days) for k in FIELDS}


def bars(syms: list[str], since: pd.Timestamp) -> sb.Bars:
    """Yahoo's daily bars with the day's true average price in the place of the open, for the finished sessions after `since`."""
    out = sb.yahoo(syms, since)
    index = sb.VENUE["idx"]["index"]
    if index not in out:
        return out
    last = sb.session_due(BOOK, time.time())
    out[index], due = sb.mend(out[index], since, last), pd.bdate_range(since + pd.Timedelta(days=1), last)
    days, stocks = due.intersection(out[index].index), [s for s in out if s != index]
    if not stocks or not len(days):
        return out
    w = official(days)
    mean = w["value"] / w["volume"].where(w["volume"] > 0) / w["close"]  # over the close: Yahoo has later splits taken out
    for s in stocks:
        d = out[s].index.intersection(days)
        out[s] = out[s].astype({"open": float})
        out[s].loc[d, "open"] = (mean[s].reindex(d) * out[s].loc[d, "close"]) if s in mean else np.nan
    return out


def foreign_banks(session: pd.Timestamp) -> pd.Series:
    """Shares held by foreign custodian banks, by Yahoo ticker, from the newest KSEI month-end file out before `session` closed."""
    for back in (1, 2):  # a month KSEI never published: the one before it
        month = session.to_period("M") - back
        if (got := SEED.get(str(month)) or _month(month, session)) is not None:
            return pd.Series(got, dtype=float).add_suffix(".JK")
        log.warning("quarter opener: KSEI offers no holdings file for %s", month)
    raise RuntimeError(f"KSEI has no holdings file for the two months before {session.date()}")


def _month(month: pd.Period, session: pd.Timestamp) -> dict[str, float] | None:
    path = CACHE / f"{month}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    for day in pd.bdate_range(month.start_time, month.end_time.normalize())[::-1][:4]:  # named after the month's last working day
        try:
            req = urllib.request.Request(KSEI.format(day), headers={"User-Agent": "paper-research-reader"})
            with urllib.request.urlopen(req, timeout=60) as r:
                z = zipfile.ZipFile(io.BytesIO(r.read()))
        except urllib.error.HTTPError as e:
            if e.code in (404, 500):  # its answers to a name it does not have
                continue
            raise
        info = z.infolist()[0]
        if pd.Timestamp(*info.date_time) >= session + pd.Timedelta(hours=16):
            return None  # it came out after the decision
        t = pd.read_csv(io.BytesIO(z.read(info)), sep="|", dtype=str, encoding="latin1").rename(columns=str.strip)
        t = t[t["Type"].str.strip() == "EQUITY"]
        got = pd.to_numeric(t["Foreign IB"].str.strip(), errors="coerce").groupby(t["Code"].str.strip()).sum()
        if len(got) < 500:
            raise RuntimeError(f"KSEI's file of {day.date()} lists only {len(got)} stocks")
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(got.to_dict()), encoding="utf-8")
        tmp.replace(path)
        return got.to_dict()
    return None


# ── the rule ──
def ranking(w: dict[str, pd.DataFrame], paid: pd.DataFrame, banks: pd.Series) -> pd.DataFrame:
    """The liquid stocks at the last row of `w`, best first: `score`, and `value`, the median rupiah a day. paid: dividends a share, by day."""
    last = w["close"].where(w["close"] > 0).ffill()
    traded = (w["volume"] > 0) & (w["value"] > 0) & (w["high"] > 0) & (w["low"] > 0)
    before = last.shift(1)
    action = w["prev"].where(w["prev"] > 0) / before  # a split or rights issue: the reference price is not the last close
    action = action.where((action - 1).abs() > 1e-4, 1.0).fillna(1.0)
    paid = paid.reindex(index=last.index, columns=last.columns).fillna(0.0).clip(upper=last * 0.5)
    level = (1 + ((last + paid) / (before * action) - 1).fillna(0.0)).cumprod().where(last.notna())
    value = w["value"].fillna(0).rolling(20, min_periods=20).median().iloc[-1]
    names = last.columns[(traded.iloc[-1] & (value >= MIN_VALUE)).to_numpy()]  # a young stock counts in the ranks it has, then drops out
    rank = lambda s: s.rank(pct=True)
    moved = sum(rank((level.iloc[-1] / level.iloc[-1 - n])[names]) for n in WINS) / len(WINS)
    score = rank(banks.reindex(names) / w["listed"].ffill().iloc[-1][names]) + moved
    return pd.DataFrame({"score": score, "value": value[names]}).dropna().sort_values("score", ascending=False, kind="stable")


def decide(session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    session = pd.Timestamp(session)
    p = idx_panel.load(session)
    days = p["index"].index
    out = [{"sym": s, "sell": 1.0, "at": "open", "why": f"held {HOLD} sessions"} for s, h in ledger["positions"].items()
           if (days > pd.Timestamp(h["day"])).sum() >= HOLD - 1]
    turn, late = quarter(next_session(session)) != quarter(session), quarter(days[-2]) != quarter(session)
    if late and any(h["day"] == session.date().isoformat() for h in ledger["positions"].values()):
        late = False  # bought today, as planned
    if not (turn or late):
        return out
    known = days if turn else days[:-1]  # late: still judged at the close of the old quarter
    w = official(known[-400:])
    paid = p["div"].reindex(known) / p["close"].reindex(known).ffill() * w["close"].ffill()  # Yahoo's dividends, in the exchange's price
    best = ranking(w, paid, foreign_banks(known[-1])).head(NAMES)
    if len(best) < NAMES:
        raise RuntimeError(f"only {len(best)} stocks can be ranked")
    when = "first session of the quarter" if turn else "one session late"
    return out + [{"sym": s, "buy": 1 / NAMES, "max_value": float(ADV * r["value"]), "at": "open",
                   "why": f"rank {n} by foreign custodians and one-year strength, {when}"} for n, (s, r) in enumerate(best.iterrows(), 1)
                  if s not in ledger["positions"]]  # a stock nobody could buy from us since last quarter still waits for its sale


# Stop rule: 1.25 x the reviewer's worst fall of 16.9%. Set on 2026-12-23, before the first trade.
BOOK = sb.Book(rule="idx-quarter-opener", file="idx_quarter_opener.json", venue="idx", decide=decide, bars=bars, halt_pct=21, tier="MOONSHOT",
               equity0=1e8, tested={"year_pct": 16.4, "sharpe": 0.99, "max_drawdown_pct": 16.9,
                                    "window": "2021-01 to 2026-12-23, reviewer's rebuild at the day's average price"})


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
