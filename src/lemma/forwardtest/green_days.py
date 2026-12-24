"""How many days, weeks and months of a paper account were green, beside the share its plan expects.

    periods(returns)  the days, weeks and months on which an account moved
    view(rule, days)  [green, all] of each from the account's own ledger days, with the planned shares of config/round22/green_plan.json

The plan is the tested share lowered to the return we plan on after luck, not the tested share itself: green days follow from the
return for the risk taken (scripts/research/round22/green_days/report.md). Made by scripts/research/round22/wire_green_days.py.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

PLAN = Path(__file__).resolve().parents[3] / "config" / "round22" / "green_plan.json"
MIN_DAYS = 20  # days with a result before a share says anything
SPAN = {"days": None, "weeks": "W", "months": "ME"}


def periods(returns: pd.Series) -> dict[str, pd.Series]:
    """`returns`: daily, as fractions, indexed by date. The days, weeks and months on which the account moved: one in cash is
    neither green nor red. Interest on idle money counts as green."""
    out = {}
    for name, freq in SPAN.items():
        r = returns if freq is None else (1 + returns).resample(freq).prod() - 1
        out[name] = r[r.abs() > 1e-9]
    return out


@lru_cache(maxsize=1)
def plan() -> dict[str, dict[str, float]]:
    return json.loads(PLAN.read_text(encoding="utf-8"))["accounts"]


def view(rule: str, days: list[dict[str, Any]]) -> dict[str, Any]:
    """{days, weeks, months: [green, all], early, need, plan}. `plan`: planned share in percent of each, or None without one."""
    r = pd.Series([d["ret_pct"] / 100 for d in days], pd.DatetimeIndex([d["day"] for d in days]), dtype=float)
    got = {k: [int((x > 0).sum()), len(x)] for k, x in periods(r).items()}
    return {**got, "early": got["days"][1] < MIN_DAYS, "need": MIN_DAYS, "plan": plan().get(rule)}
