"""Small US companies that round 22 says not to hold, with the reasons: a dated list, not a live check.
`lookup` also answers for Jakarta stocks, from the daily list of weak quarters (weak_quarter.py, round 23).

Lab nasdaq_small (scripts/research/round22/nasdaq_small/report.md, part 2), companies worth $40m to $1bn. The list is
config/round22/us_do_not_hold.csv, made by scripts/research/round22/wire_do_not_hold.py from the newest research run; that
script says how to make a newer one. A company leaves the warning by itself once its newest reason is too old to count.
It is a reason not to own the stock, never a reason to sell it short: the shorts lost money.
"""

from __future__ import annotations

import csv
from datetime import UTC, date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from lemma.data import weak_quarter

LIST = Path(__file__).resolve().parents[3] / "config" / "round22" / "us_do_not_hold.csv"
US = {"US", "NASDAQ", "NYSE", "AMEX", "ARCA", "BATS"}
DAYS, YEAR = 63, 250  # sessions a reason counts for; a share merger and a new listing count for a year
# reason in the list: (plain words, does it count toward ODDS, times in 100 it did worse than the small-company fund)
WORDS: dict[str, tuple[str, bool, int]] = {
    "reverse split (a year)": ("it merged its shares (a reverse split) in the past year", True, 81),
    "new listing under $300m (first year)": ("it is in its first year on the exchange", False, 77),
    "late report (NT 10-Q, NT 10-K)": ("it said its financial report would be late", True, 66),
    "S-1 while already listed": ("it filed to sell new shares", True, 71),
    "share sale without prospectus (3.02)": ("it sold new shares privately", True, 65),
    "form D": ("it raised money from private investors", True, 65),
    "PRE 14C or DEF 14C": ("its largest owners decided something without a vote of the others", True, 71),
    "listing notice (3.01)": ("the exchange warned that it may lose its listing", True, 57),
    "equity line": ("it signed a deal to keep selling new shares to one buyer", True, 76),
    "registered direct offering": ("it sold new shares straight to a few investors", True, 69),
    "bid price notice": ("its share price fell under the exchange's $1 minimum", True, 72),
    "says it regained compliance": ("it only just met the exchange's rules again", True, 69),
    "jump over 6% on news without figures, under $150m": ("it jumped over 6% on news that held no figures", False, 64),
    "filing score worst 2%": ("its filings score among the worst 2% of companies", False, 77),
    "filing score worst 5%": ("its filings score among the worst 5% of companies", False, 73),
    "filing score worst 10%": ("its filings score among the worst 10% of companies", False, 69),
}
SCORES = ("filing score worst 2%", "filing score worst 5%", "filing score worst 10%")  # one fact in three sizes: keep the first
ODDS = {1: (58, -8), 2: (65, -21), 3: (71, -31), 4: (75, -37), 5: (79, -43)}  # reasons or more: fell in 126 sessions, of 100; median %


@lru_cache(maxsize=1)
def listed() -> dict[str, dict[str, str]]:
    with LIST.open(encoding="utf-8", newline="") as f:
        return {r["ticker"]: r for r in csv.DictReader(f)}


def lookup(symbol: str, today: date | None = None) -> dict[str, Any] | None:
    """{as_of, known, reasons, fell, middle_pct, worse} for a US symbol on the list whose reasons still count, else None.
    `fell` of 100 companies with this many reasons fell in the next half year, the middle one by `middle_pct`. A company
    whose reasons were not counted that way gets `worse` instead: times in 100 it trailed the small-company fund (IWM).
    An IDX symbol gets weak_quarter.lookup's {as_of, known, report, yield_pct} instead."""
    prefix, _, ticker = symbol.upper().partition(":")
    if prefix == "IDX":
        return weak_quarter.lookup(ticker, today)
    row = listed().get(ticker.replace(".", "-")) if prefix in US else None
    if row is None:
        return None
    why = row["reasons"].split(" + ")
    score = next((s for s in SCORES if s in why), None)
    why = [w for w in why if w not in SCORES or w == score]
    life = YEAR if {"reverse split (a year)", "new listing under $300m (first year)"} & set(why) else DAYS
    if np.busday_count(row["known"], today or datetime.now(UTC).date()) > life:
        return None
    n = min(sum(WORDS[w][1] for w in why), max(ODDS))
    fell, middle = ODDS[n] if n else (None, None)
    return {"as_of": row["as_of"], "known": row["known"], "reasons": [WORDS[w][0] for w in why], "fell": fell, "middle_pct": middle,
            "worse": None if n else max(WORDS[w][2] for w in why)}
