"""Where a paper account stands against its pass and drop rules, written before the results (config/paper_rules.yaml).

    view(status)  {state, result_pct, checks, ...} for one account, or None without rules

It only reports: nothing here stops an account or changes an order. `result_pct` is what the lab's rules measure, the sum of the account's daily
returns, less its usual share of its market, and less Treasury bills where the rule says so. A few percent apart from the "Return so far" of the card
is normal. The rules come from scripts/research/round23/paper_gap_2, through scripts/research/round23/wire_pass_drop.py.
"""

from __future__ import annotations

import logging
import threading
import time
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.forwardtest import bot
from lemma.forwardtest.green_days import MIN_DAYS

log = logging.getLogger(__name__)
RULES = Path(__file__).resolve().parents[3] / "config" / "paper_rules.yaml"
SOURCE = {"SPY": "^SP500TR", "^JKSE": "^JKSE", "^TWII": "^TWII", "BTC-USD": "BTC-USD", "bills": "^IRX"}  # SPY with its dividends, as in the lab
SETTLE = timedelta(days=2)  # after a check date: New York's day is written the next day in UTC
AGAIN = 3600.0
GAP = timedelta(days=5)  # a long weekend: an index or an account whose last day is older than this has stopped, and is not judged on half its days

_lock = threading.Lock()
_moves: dict[str, pd.Series] = {}  # daily moves in percent; for bills, the interest of one day
_asked: float | None = None


@lru_cache(maxsize=1)
def rules() -> dict[str, dict[str, Any]]:
    return yaml.safe_load(RULES.read_text(encoding="utf-8"))["accounts"]


def _load() -> None:
    from lemma.quant.data import closes  # late: only an account past its first weeks needs it

    for name, yahoo in SOURCE.items():
        try:
            c = closes(yahoo)
            _moves[name] = c / 365.25 if name == "bills" else 100 * c.pct_change()
        except Exception:
            log.exception("no %s closes for the paper rules", yahoo)  # the old ones stay; asked again in an hour


def moves() -> dict[str, pd.Series]:
    """What has been read so far. It is read in the background, once an hour: the page must not wait for Yahoo."""
    global _asked
    with _lock:
        if _asked is None or time.monotonic() - _asked > AGAIN:
            _asked = time.monotonic()
            threading.Thread(target=_load, name="paper-rules", daemon=True).start()
    return _moves


def result(rule: dict[str, Any], days: list[dict[str, Any]], until: str) -> float | None:
    """The account's result in percent up to and including the day `until`, as its rule measures it. None while its index is not there, or
    stopped well before the account's last day."""
    days = [d for d in days if d["day"] <= until]
    if not days:
        return None
    got, beta = sum(d["ret_pct"] for d in days), rule.get("beta", 0.0)
    need = [n for n in (rule.get("market"), "bills" if rule["less_bills"] else None) if n]
    if not need:
        return got
    have, span = moves(), pd.date_range(days[0]["day"], days[-1]["day"])
    if any(n not in have or have[n].index[-1] < span[-1] - GAP for n in need):
        return None
    interest = float(have["bills"].reindex(have["bills"].index.union(span)).ffill().reindex(span).sum()) if rule["less_bills"] else 0.0
    market = float(have[rule["market"]].reindex(span).sum()) if rule.get("market") else 0.0
    return got - interest - beta * (market - interest)


def _enough(rule: dict[str, Any], since: float | None, days: list[dict[str, Any]], closed: int, on: date) -> dict[str, list[int]]:
    """What the rule wants before a result counts: {name: [so far, needed]}."""
    weekends = (on - datetime.fromtimestamp(since, UTC).date()).days // 7 if since else 0
    so_far = {"days": len(days), "trades": closed, "weekends": weekends}
    return {k: [so_far[k], n] for k, n in {"days": MIN_DAYS, **rule["needs"]}.items()}


def _closed_by(trades: list[dict[str, Any]], day: str) -> int:
    when = (t.get("closed") or t.get("day") for t in trades)  # seconds in the coin accounts, a date in the stock ones
    return sum((w[:10] if isinstance(w, str) else datetime.fromtimestamp(w, UTC).date().isoformat()) <= day for w in when)


def view(s: dict[str, Any], now: datetime | None = None) -> dict[str, Any] | None:
    """`s`: an account's status(). `state`: ended (it fell too far, or a check date found it at or under its end line), early (too few days,
    trades or weekends to say), waiting (its index is not there yet, or its own days stop short of a
    check), below (today it is under its end line, drawn straight from one check to
    the next) or on_plan.
    The first check that decides stands. A check that found too little to judge decides nothing."""
    rule = rules().get(s["rule"])
    if rule is None or (s["error"] or "").startswith(bot.BROKEN):
        return None
    today = (now or datetime.now(UTC)).date()
    checks = [{**c, "result_pct": None, "verdict": None} for c in rule["checks"]]
    out = {"state": "early", "why": None, "result_pct": None, "line_pct": None, "checks": checks,
           **{k: rule.get(k) for k in ("planned_pct", "fall_pct", "market", "beta", "less_bills", "note", "luck_passes_pct", "years_alone")}}
    enough = _enough(rule, s["since"], s["days"], s.get("closed") or 0, today)
    out["enough"] = enough
    if s["state"] == "killed" or (s["max_drawdown_pct"] or 0) >= rule["fall_pct"]:
        return out | {"state": "ended", "why": "fall"}
    if any(have < need for have, need in enough.values()):
        for c in checks:
            c["verdict"] = "early" if today >= date.fromisoformat(c["day"]) + SETTLE else None
        return out
    L = bot._read(f"{rule['ledger']}.json", {}, "idx" if s["venue"] == "idx" else "crypto")  # all days: a status holds the last 90
    days, trades = L.get("days") or s["days"], L.get("trades") or []
    decided = None
    for c in checks:
        day = date.fromisoformat(c["day"])
        if today < day + SETTLE:
            break
        by = [d for d in days if d["day"] <= c["day"]]
        got = _enough(rule, s["since"], by, _closed_by(trades, c["day"]) if "trades" in rule["needs"] else 0, day)
        if any(have < need for have, need in got.values()):
            c["verdict"] = "early"
            continue
        x = result(rule, days, c["day"]) if date.fromisoformat(days[-1]["day"]) >= day - GAP else None
        if x is None:
            return out | {"state": "waiting"}
        c["result_pct"] = round(x, 2)
        c["verdict"] = "ended" if x <= c["ends_pct"] else "kept" if x >= c["keeps_pct"] else "open"
        if c["verdict"] != "open":
            decided = c["verdict"]
            break
    x = result(rule, days, today.isoformat())
    if x is None:
        return out | {"state": "waiting"}
    out["result_pct"] = round(x, 2)
    if decided == "ended":
        return out | {"state": "ended", "why": "check"}
    on = [date.fromisoformat(c["day"]).toordinal() for c in checks]
    line = float(np.interp(today.toordinal(), on, [c["ends_pct"] for c in checks]))  # ours, for the days between two checks; the lab judges only on a check
    return out | {"line_pct": round(line, 1), "state": "below" if x <= line else "on_plan"}
