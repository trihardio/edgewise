"""Filing Drift, fresh news only, hedged, on paper (round 22, us_books_2 lab): the hedged first-auction account without the old news.

Many companies put their results in a press release days before the full report. By the time the report is out the market has had the news.
This account buys the same picks as `filing_drift_fast.HEDGED`, at the same auctions, with the same short in IWM, but leaves out a company whose
results came out 3 to 63 sessions before the session it would buy in. Counted from the first session that could open on the news.

- The results: the company's last 8-K notice with item 2.02, in New York time (`filing_drift.notices`). None in 63 sessions: the report is the news, so it
  is bought.
- The date is asked once, before the auction. A pick whose date could not be read by then is not bought, and `missed` says so.
- A buy without a trade that day waits for the next close, as in the other two accounts, but only while the news is fresh.

The picks come from the scan of `filing_drift_fast`, which has to run: this module reads its file and asks the SEC for one list a pick.

Which test this is: the lab and its reviewer tested a blend of five versions chosen each January, some with companies up to $2 billion. That blend cannot
run on the live reader, which reads the insider filings of companies under $300 million only and keeps no other evening scores. So this is the
simple form ($50 to 300 million, score over .98, 21 sessions, 20 places), and `tested` is its own result with the dead companies in.
In that form the rule did not add to the return (24.0% a year against 24.4% for the same account without it). It made 16% fewer trades and
fell 9% at worst, not 12%. In the blend it added 3 to 4 points a year.
"""

from __future__ import annotations

import copy
import logging
import time
from dataclasses import replace
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import filing_drift_fast as ff
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
CACHE = bot.ROOT / "data/cache/filing_drift_fresh"  # scan.json: when each pick's results came out, this account's quotes, what was missed
OLD, LOOK = 3, 63  # news of 3 sessions and more is old; before 63 sessions it belongs to the quarter before
QUIET = 86_400     # seconds without a reading of the feed after which the scan counts as standing still

BOOK = replace(ff.HEDGED, rule="us-filing-drift-fresh-hedged", file="us_filing_drift_fresh_hedged.json",
               halt_pct=15,  # 1.25 x 9 is 11, and no account stops before 15
               tested={"year_pct": 24.0, "sharpe": 2.18, "max_drawdown_pct": 9, "window": "2016 to 2026-12-21", "trades": 692, "win_pct": 61,
                       "note": "the simple form that trades here, dead companies in, the short changed at the next open; without the fresh-news rule the same "
                               "account made 24.4%, Sharpe 2.06, worst fall 12%; the reviewer's blend of five versions made 25.7%, Sharpe 2.45, worst fall 8%"})


def _key(p: dict[str, Any]) -> str:
    return f"{p['sym']}|{p['accepted']}"


def news(p: dict[str, Any]) -> dict[str, Any]:
    """How old the results are in the session of the pick, and the last session in which they are still fresh."""
    a = fd._at(p["session"]) - 1
    age = fd.notices(fd.company(p["cik"])["notices"], np.zeros(130), a)["g_age"]
    if not age <= LOOK:  # none found, or the results of the quarter before
        return {"session": p["session"], "age": None, "buy": True}
    return {"session": p["session"], "age": int(age), "buy": age < OLD, "until": str(uf.sessions()[a + OLD - int(age)].date())}


def read(K: dict[str, Any], S: dict[str, Any], since: float, now: float) -> None:
    """Ask for the date of the results behind every new pick, before its auction."""
    for p in S["picks"]:
        if _key(p) in K["news"] or p["made"] < since:
            continue
        if now >= ff.deadline(pd.Timestamp(p["session"]), p["at"]):
            ff.miss(K, p["session"], p["sym"], "the date of its results was not read before the auction")
            K["news"][_key(p)] = {"session": p["session"], "age": None, "buy": False}
        else:
            K["news"][_key(p)] = news(p)


def mine(S: dict[str, Any], K: dict[str, Any]) -> dict[str, Any]:
    """The shared scan as this account sees it: the fresh picks alone, and its own quotes."""
    known = [(p, K["news"].get(_key(p), {"buy": False})) for p in S["picks"]]
    return S | {"quotes": K["quotes"], "picks": [p | {k: n[k] for k in ("until",) if k in n} for p, n in known if n["buy"]]}


def load() -> dict[str, Any]:
    return {"news": {}} | ff.load(CACHE)


def tick(now: float | None = None) -> None:
    """One guarded look: quotes for its own orders, the age of the news behind new picks, then the account."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    was = copy.deepcopy(ff.BLANK) | bot._read(BOOK.file, {})
    if ff.finished(was) or bot.lid_closed():
        return
    S, K = ff.load(), load()
    before = copy.deepcopy(K)
    ff.quotes(K, [was], t)
    if t >= K["until"] and was["since"]:
        try:
            # shortcut: the scan ends when both first-auction accounts have hit their stop; if that happens, call ff's read_feed, evening and score here
            if t - S["polled"] > QUIET:
                raise RuntimeError("the scan of Filing Drift, first auction, stands still")
            read(K, S, was["since"], t)
            K["until"], K["error"] = 0.0, None
        except Exception as e:  # shown by status and tried again until the auction
            log.exception("filing drift, fresh news: the picks could not be read")
            K["until"], K["error"] = t + ff.RETRY, f"{type(e).__name__}: {str(e)[:150]}"
    ff.tidy(K, t)
    kept = {_key(p) for p in S["picks"]}
    K["news"] = {k: n for k, n in K["news"].items() if k in kept}
    if K != before:
        ff.save(K, CACHE)
    ff.run(BOOK, was, mine(S, K), t)


def status() -> list[dict[str, Any]]:
    """For the API. Reads files only. `news`: the age of the results behind each recent pick, in sessions, and whether it was bought for that."""
    S, K = ff.load(), load()
    out = ff.status((BOOK,), S | {"error": K["error"] or S["error"], "missed": sorted(S["missed"] + K["missed"], key=lambda m: m["day"])})
    return [s | {"news": [{"sym": k.split("|")[0], **n} for k, n in K["news"].items()]} for s in out]
