"""The paper strategies that are code, not YAML, for the Strategy Tester: name, letter, tested figures, live account.

config/paper_books.yaml describes them; each round's module (round19.py, round20.py) has the live accounts. The letter follows the A to F gates in
spirit, on figures a portfolio has: one failed check is C, two are D, and a critical one is D by itself. The rule was
written on 2026-12-23, after these results were known, so a letter sorts the list and proves nothing. It stays out of
backtest/grade.py on purpose: the Screener and the Brief act on those grades.
"""

from __future__ import annotations

import re
import threading
import time
from collections.abc import Callable
from functools import lru_cache, partial
from importlib import import_module
from math import prod
from pathlib import Path
from types import ModuleType
from typing import Any

import yaml

from lemma.forwardtest import bot

ROOT = Path(__file__).resolve().parents[3]
EVERY = 30  # seconds between looks
MIN_SHARPE, A_SHARPE = 1.0, 1.5
RECENT_YEARS, RECENT_MIN = 3, 5.0  # the last three calendar years must average more than a savings rate, % a year
KIND = re.compile(r"(?:^|(?<=[:;] ))(\w*(?:Error|Exception|Timeout|Down|Busy)): ")  # "RuntimeError: no bars yet; us: RuntimeError: …"
SHOWN = 40  # positions sent to the screen; `n_positions` counts all of them


def _yaml(name: str) -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def catalog() -> dict[str, dict[str, Any]]:
    return _yaml("paper_books.yaml")


@lru_cache(maxsize=1)
def _max_fall() -> float:
    return float(_yaml("risk.yaml")["backtest_gates"]["max_drawdown_pct"])


def _a_year(returns: list[float]) -> float:
    return (prod(1 + r / 100 for r in returns) ** (1 / len(returns)) - 1) * 100


def grade(review: str, tested: dict[str, Any], years: dict[int, float]) -> dict[str, Any]:
    """{grade, checks: [{label, value, ok, critical}]} from the reviewer's verdict, the tested figures and the years."""
    recent = sorted(years)[-RECENT_YEARS:]
    recent_a_year = _a_year([years[y] for y in recent])
    without_best = _a_year([*sorted(years.values())[:-1], 0.0])  # the best year made flat, as the reviewers did
    fall, sharpe = tested["max_drawdown_pct"], tested["sharpe"]
    rows = [
        ("The reviewer's rebuild agreed", "yes" if review == "HOLDS" else "came out weaker", review == "HOLDS", False),
        (f"Worst fall within {_max_fall():g}%", f"{fall:g}%", fall <= _max_fall(), False),
        (f"Sharpe {MIN_SHARPE:g} or better", f"{sharpe:g}", sharpe >= MIN_SHARPE, False),
        ("Earns without its best year", f"{without_best:+.1f}% a year", without_best > 0, True),
        (f"Over {RECENT_MIN:g}% a year since {recent[0]}", f"{recent_a_year:+.1f}% a year", recent_a_year > RECENT_MIN, True),
    ]
    checks = [dict(zip(("label", "value", "ok", "critical"), r, strict=True)) for r in rows]
    failed = [c for c in checks if not c["ok"]]
    if not failed:
        letter = "A" if sharpe >= A_SHARPE else "B"
    else:
        letter = "D" if len(failed) > 1 or failed[0]["critical"] else "C"
    return {"grade": letter, "checks": checks}


@lru_cache(maxsize=1)  # a round file written while the app runs waits for the reload: its modules may not match the code already loaded
def rounds() -> list[ModuleType]:
    """Every round<N>.py beside this file, oldest first, so a new round runs and is listed without a change here."""
    names = sorted(p.stem for p in Path(__file__).parent.glob("round[0-9]*.py"))
    return [import_module(f"lemma.forwardtest.{n}") for n in names]  # late: they import the bot, which the API loads first


def _accounts(markets: tuple[str, ...]) -> list[dict[str, Any]]:
    return [s for m in rounds() for market in markets for s in bot.past_broken(partial(m.status, market))]


def live(market: str) -> list[dict[str, Any]]:
    """The accounts of one market, WIN first."""
    return sorted(_accounts((market,)), key=lambda s: s["tier"] != "WIN")


def start(wait: Callable[[float], None] = time.sleep) -> None:
    """One thread for all of them: a Jakarta or New York book downloads for a minute or two after its close, and the 15-second
    bots must not wait for that. In order of round: Miner All reuses the hours that the ML Book of round 19 has just read."""
    mods = rounds()

    def loop() -> None:
        while True:
            for m in mods:
                m.tick()
            wait(EVERY)

    threading.Thread(target=loop, name="paper-books", daemon=True).start()


def statuses() -> list[dict[str, Any]]:
    return _accounts(("idx", "crypto"))


def trouble(error: str | None) -> dict[str, str | None]:
    """{error, waits}: what stopped an account's last run, in words. A RuntimeError is the account's own check that its data
    is there: it waits and tries again by itself, unless it asks for a script to be run."""
    if not error:
        return {"error": None, "waits": None}
    why = KIND.sub("", error)
    if set(KIND.findall(error)) == {"RuntimeError"} and "scripts/" not in why:
        return {"error": None, "waits": re.sub(r"\bNAV\b", "value", why).rstrip(".")}
    return {"error": why if " " in why else error, "waits": None}  # "KeyError: 'days'" keeps its class: alone it says nothing


def listing() -> list[dict[str, Any]]:
    """Every coded paper strategy, best letter first. A book without a catalog entry raises: it must not go missing."""
    out = []
    for s in statuses():
        c = catalog()[s["rule"]]
        pos = s["positions"]
        if (s["error"] or "").startswith(bot.BROKEN):  # a blank account's figures are not this one's
            s = s | {"state": "unreadable", "equity": None, "return_pct": None, "max_drawdown_pct": None, "closed": None}
        out.append({
            "rule": s["rule"], "market": s["venue"], "currency": s.get("currency") or "USDT",
            **{k: c[k] for k in ("name", "round", "review", "what", "warning")},
            "years": [{"year": y, "ret_pct": r} for y, r in sorted(c["years"].items())], "tested": s["tested"],
            **grade(c["review"], s["tested"], c["years"]),
            **{k: s[k] for k in ("state", "since", "equity", "return_pct", "max_drawdown_pct")},
            **trouble(s["error"]), "next_try": s.get("next_try") or None, "missed": bool(s.get("missed")),
            "halt_pct": s.get("halt_pct"), "closed": s.get("closed"),
            "n_positions": len(pos), "n_orders": len(s.get("orders") or []),
            "positions": [{"symbol": p.get("symbol") or p.get("sym"), "side": p.get("side") or "long",
                           "weight": p.get("weight")} for p in pos[:SHOWN]]})
    return sorted(out, key=lambda b: (b["grade"], -b["tested"]["sharpe"]))
