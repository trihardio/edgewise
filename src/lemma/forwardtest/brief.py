"""The forward-test brief: the paper account's day or week, judged by plain rules (Rassam, 2026-11-29). No AI, no orders.

For the Strategy Tester's "Forward test" tab. A day runs midnight to midnight and a week Monday to Sunday, in the app's
display timezone. Each brief holds:
- every position open at the end: why it was taken, its conditions at entry, and how it is doing;
- every trade closed in the period, with what went wrong and what to test for each loss;
- each strategy's whole forward test so far, against its own backtest and `forward_test_gates` (config/risk.yaml).

Only trades whose setup is known (setups.py: recorded or matched) count for a strategy. R is profit or loss divided by
the amount at risk when the trade filled, after costs, so trades of different sizes and currencies add up; money never
does across markets. A strategy "keeps losing" when it averages below 0R over at least LOSING_TRADES closed trades
entered on at least LOSING_DAYS different days: twenty trades opened in one burst are one bet, not twenty.

A loss is explained only by what was measured: the best price it reached, where the price went in the 24 hours after a
stop, Bitcoin's move while it was open (crypto), the fill against the setup's entry, its costs, the setup's own grade
and how many like it were opened with it. Each fix is something to backtest, not a finding: most losses are normal.

A thread in the API (start) writes a finished day or week to data/forwardtest/ within five minutes, or when the app next
opens (up to a week back). The running day and week are worked out on request and never saved.
"""

from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from bisect import bisect_right
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from lemma.core.jsonsafe import sanitize
from lemma.forwardtest import broker, hand, setups
from lemma.portfolio import risk as riskmod
from lemma.screener import limits, today
from lemma.screener.scan import TF_SECONDS

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "data" / "forwardtest"
log = logging.getLogger("lemma.forwardtest")

DAY = 86_400
PERIODS = ("day", "week")
LOSING_TRADES, LOSING_DAYS = 10, 3
TOGETHER = 1_800       # trades of one strategy and side opened within 30 minutes of each other
CROWD = 4              # this many others opened together makes a loss part of one bet
FRESH = 900            # a period that ended under 15 minutes ago: the ledger's own marks still describe its end
CACHE_S = 120
BTC = "BINANCE:BTCUSDT.P"
EVIDENCE = ("recorded", "matched")

_lock = threading.Lock()
_started = False
_live: dict[tuple[str, str], tuple[float, dict[str, Any]]] = {}


# ── periods ──────────────────────────────────────────────────
def window(period: str, key: str) -> tuple[float, float]:
    """Start and end (unix seconds) of a day "2026-11-29" or a week "2026-W48". ValueError for anything else."""
    if period == "day" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", key):
        first, days = date.fromisoformat(key), 1
    elif period == "week" and (m := re.fullmatch(r"(\d{4})-W(\d{2})", key)):
        first, days = date.fromisocalendar(int(m[1]), int(m[2]), 1), 7
    else:
        raise ValueError("A day looks like 2026-11-29 and a week like 2026-W48.")

    def midnight(d: date) -> float:
        return datetime(d.year, d.month, d.day, tzinfo=today._tz()).timestamp()

    return midnight(first), midnight(first + timedelta(days=days))


def key_for(period: str, t: float) -> str:
    d = datetime.fromtimestamp(t, today._tz()).date()
    if period == "day":
        return d.isoformat()
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def _active(state: dict[str, Any], start: float, end: float) -> bool:
    return (any(x["opened"] < end and x.get("closed", end) >= start for x in [*state["positions"], *state["trades"]])
            or any(start <= u["ended"] < end for u in state["unfilled"]))


# ── one trade in R ───────────────────────────────────────────
def _dir(x: dict[str, Any]) -> int:
    return 1 if x["side"] == "long" else -1


def _in_r(x: dict[str, Any], price: float | None) -> float | None:
    """A price as R from the entry, before costs."""
    return None if price is None or not x["risk"] else _dir(x) * (price - x["entry"]) * x.get("qty0", x["qty"]) / x["risk"]


def _evidence(x: dict[str, Any]) -> dict[str, Any] | None:
    su = x.get("setup")
    return su if su and su["how"] in EVIDENCE else None


def _order(x: dict[str, Any]) -> str:
    """Limit entries are judged apart from the rest: another price, and only some of them ever fill. So are the IDX
    bot's near-misses (bot.py, 2026-12-13): bought before the strategy's entry fired, so they are not its trades."""
    if x.get("type") == "limit":
        return "limit"
    return "near_miss" if (x.get("setup") or {}).get("near_miss") else "market"


def _at(x: dict[str, Any], until: float) -> dict[str, Any]:
    """The trade's size and partials as they stood at `until`: a past period must not use a later partial."""
    parts = [q for q in x.get("parts") or [] if q["t"] < until]
    full = x.get("qty0", x["qty"])
    return {"qty": full - sum(q["qty"] for q in parts), "parts": parts, "banked": sum(q["pnl"] for q in parts)}


def _view(x: dict[str, Any], high: float | None, low: float | None, peers: list[dict[str, Any]]) -> dict[str, Any]:
    """What the open and closed lists share."""
    su, init = x.get("setup"), x.get("init") or {}
    best, worst = (high, low) if x["side"] == "long" else (low, high)
    plan = (su or {}).get("plan") or {}
    # adverse distance between the setup's entry and the fill, in the setup's own R
    late = None
    if _evidence(x) and plan.get("entry") and plan.get("stop") and plan["entry"] != plan["stop"]:
        late = _dir(x) * (x["entry"] - plan["entry"]) / abs(plan["entry"] - plan["stop"])
    crowd = sum(1 for p in peers if p is not x and _evidence(p) and _evidence(x) and p["side"] == x["side"]
                and p["setup"]["spec"] == su["spec"] and _order(p) == _order(x) and abs(p["opened"] - x["opened"]) <= TOGETHER)
    target = init.get("target", x["target"])
    best_r, worst_r = _in_r(x, best), _in_r(x, worst)
    return {**{k: x.get(k) for k in ("id", "symbol", "market", "side", "entry", "opened", "currency", "leverage")},
            "qty": x.get("qty0", x["qty"]),  # the size it opened with: R is always against its first risk
            "order": _order(x), "stop": x["stop"], "target": x["target"], "first_stop": broker.first_stop(x), "first_target": target,
            "managed": bool(x.get("exits")), "parts": x.get("parts") or [], "risk": x["risk"], "rr": _in_r(x, target), "setup": su, "why": why(su), "crowd": crowd, "late_r": late,
            "best_r": None if best_r is None else max(0.0, best_r),
            "worst_r": None if worst_r is None else min(0.0, worst_r)}


def why(su: dict[str, Any] | None) -> str:
    """Why the trade was taken, in one line."""
    if not su:
        return "No Screener setup is known for this trade, so why it was taken is not recorded."
    if str(su["spec"]).startswith(limits.SPEC):
        return (f"{su['thesis']} No strategy backs it: {su['met']} of {su['total']} chart checks agreed. "
                f"Trade grade {su['grade']}, {su['rr']:.1f}R to the target.")
    met = f"{su['met']} of {su['total']} conditions held"
    if su.get("conditions"):
        rules, confs = ([c for c in su["conditions"] if c["kind"] == k] for k in ("rule", "confluence"))
        met = f"{sum(c['ok'] for c in rules)} of {len(rules)} entry rules and {sum(c['ok'] for c in confs)} of {len(confs)} confluences held"
    text = f"{su['strategy']} on {su['tf']} {'fired' if su['fired'] else 'was setting up'}: {met}. Trade grade {su['grade']}"
    text += f", {su['rr']:.1f}R to the target." if su.get("rr") else "."
    if su.get("order") == "limit":
        text += f" Entered with a limit at the {su['level']}."
    if su.get("near_miss"):
        text += " A near-miss the IDX bot bought at market before the entry fired: untested, judged apart."
    if su["how"] == "possible":
        return (f"Not sure: the Screener listed this coin and side before the trade, but with another stop. That setup: {text}")
    return text


# ── judging an open position ─────────────────────────────────
def assess(v: dict[str, Any]) -> tuple[str, str]:
    """(status, what to do). `v`: r, best_r, to_stop_r, to_target_r, rr, held, limit, setup."""
    r, best = v["r"], v["best_r"]
    if r is None:
        return "No price", "Its price could not be read, so it is not judged here."
    if v["limit"] and v["held"] > v["limit"] and not v.get("managed"):
        return "Overdue", (f"Its strategy closes a trade after {span(v['limit'])}. This one has no time limit, so "
                           "close it by hand to follow the strategy.")
    if v["to_stop_r"] <= 0.3:
        return "Near stop", f"{max(v['to_stop_r'], 0):.1f}R from its stop. Leave the stop where it is: moving it away makes the loss bigger."
    if v["rr"] and v["to_target_r"] is not None and v["to_target_r"] <= 0.2 * v["rr"]:
        return "Near target", f"{max(v['to_target_r'], 0):.1f}R from its target. The target closes it."
    if best is not None and best >= 1 and r <= 0.4 * best:
        return "Gave back", f"It was up {best:.1f}R and is now at {r:+.1f}R. Decide now whether a break-even stop is part of this test."
    if r >= 0.5:
        return "Working", "Moving its way. Nothing to do."
    if r <= -0.3:
        return "Losing", "Against you, but the stop is not close. Nothing to do: the stop decides."
    return "Flat", "No clear move yet. Nothing to do."


def exit_steps(su: dict[str, Any] | None, best: float | None) -> str | None:
    """The strategy's own exit steps that the price reached on a trade from before paper ran them (D-128)."""
    hit = [t for t in ((su or {}).get("plan") or {}).get("tps") or [] if best is not None and best >= t["r"]]
    if not hit:
        return None
    steps = " and ".join(f"{t['pct']:.0f}% at {t['r']:g}R" for t in hit)
    return f"Its strategy would have taken off {steps}. This trade is from before paper trades did that, so its result differs from the strategy's."


def span(seconds: float) -> str:
    h = seconds / 3_600
    n, unit = (h, "hour") if h < 48 else (h / 24, "day")
    if h < 1:
        n, unit = max(1, seconds / 60), "minute"
    n = round(n) if n >= 3 else round(n, 1)
    return f"{n:g} {unit}{'' if n == 1 else 's'}"


# ── reviewing a loss ─────────────────────────────────────────
CONCLUSION = {
    "manual": "Closed by hand before its stop, so it says little about the strategy.",
    "early": "The bot closed it early, before its stop, on an early-exit rule.",
    "stopped_early": "The direction was right, but the stop was too close.",
    "gave_back": "The entry worked, but nothing protected the gain.",
    "market": "Bitcoin moved against it while it was open.",
    "no_follow": "It never moved your way: the entry did not work.",
    "late": "The entry was late.",
    "costs": "Fees and funding made up a large part of this loss.",
    "weak": "The setup was weak from the start.",
    "crowd": "It was one of many trades that were really one bet.",
    "no_setup": "Its setup is unknown, so it cannot be judged against a strategy.",
}
CAUSE = {  # the short form the strategy table counts
    "manual": "closed by hand", "early": "closed early by a rule", "stopped_early": "stop too close", "gave_back": "gain given back",
    "market": "Bitcoin against it", "no_follow": "never worked", "late": "late entry", "costs": "high costs",
    "weak": "weak setup", "crowd": "opened in a crowd", "no_setup": "setup unknown",
}
FIX = {
    "manual": "Let the stop or the target close it, so the result tests the strategy.",
    "early": "Compare it with where its stop or target would have closed it; switch the rule off if that keeps winning.",
    "stopped_early": "Backtest a wider stop. The size shrinks with it, so the risk stays the same.",
    "gave_back": "Backtest taking part off at 1R, or a break-even stop at 1R, against the plain exit. Both also cut winners short.",
    "market": "Backtest a Bitcoin filter: no new longs while Bitcoin falls and no new shorts while it rises.",
    "no_follow": "Backtest waiting for one more closed candle in the trade's direction before entering.",
    "late": "Use a limit order at the setup's entry, or skip it once the price is more than 0.25R past it.",
    "costs": "Skip setups with a stop this close: the closer the stop, the more R the fees take.",
    "weak": "Keep to setups that fired, graded C or better, from a live strategy.",
    "crowd": "Open fewer trades of one strategy and side at a time, or cut the size of each.",
    "no_setup": "Open trades with the Screener's Paper button, which saves the setup.",
}


def review(v: dict[str, Any]) -> dict[str, Any]:
    """Why a trade lost and what to test. `v`: a closed view plus after_r, after_h and btc_pct (+ helped, - hurt)."""
    su = v["setup"] if v["setup"] and v["setup"]["how"] in EVIDENCE else None
    best, found = v["best_r"], {}
    if v["reason"] == "manual":
        found["manual"] = f"You closed it at {v['r']:+.1f}R."
    if v["reason"] == "early":
        found["early"] = f"Closed at {v['r']:+.1f}R by the early exit: {v.get('detail') or 'rule not recorded'}."
    if v["after_r"] is not None and v["after_r"] >= 1:
        hit = f", past its {v['rr']:.1f}R target" if v["rr"] and v["after_r"] >= v["rr"] else ""
        found["stopped_early"] = f"In the {span(v['after_h'] * 3_600)} after the stop the price reached {v['after_r']:+.1f}R from the entry{hit}."
    if best is not None and best >= 1:
        found["gave_back"] = f"It was up {best:.1f}R before it turned."
    if v["btc_pct"] is not None and v["btc_pct"] <= -1:
        found["market"] = f"Bitcoin moved {abs(v['btc_pct']):.1f}% the wrong way for it while it was open."
    if best is not None and best < 0.3 and "stopped_early" not in found:  # the price did go its way, after the stop
        found["no_follow"] = f"Its best point was {best:.1f}R."
    if v["late_r"] is not None and v["late_r"] >= 0.25:
        found["late"] = f"It filled {v['late_r']:.1f}R worse than the setup's entry, {span(max(60, v['opened'] - su['seen']))} after the scan."
    if v["cost_r"] is not None and v["cost_r"] >= 0.15:
        found["costs"] = f"Fees and funding cost {v['cost_r']:.2f}R."
    if su:
        weak = [t for t, on in ((f"it was graded {su['grade']}", su["grade"] in ("D", "F")),
                                ("its strategy is retired", su.get("watch_only")),
                                (f"no strategy backs it ({su['met']} of {su['total']} chart checks agreed)"
                                 if str(su["spec"]).startswith(limits.SPEC) else
                                 f"it had not fired ({su['met']} of {su['total']} conditions)", not su["fired"])) if on]
        if weak:
            missing = [c["name"] for c in su.get("conditions") or [] if not c["ok"]]
            found["weak"] = f"{weak[0][0].upper()}{', '.join(weak)[1:]}.{' Missing: ' + '; '.join(missing) + '.' if missing else ''}"
        if v["crowd"] >= CROWD:
            found["crowd"] = f"{v['crowd']} other {su['strategy']} {v['side']}s were opened within 30 minutes of it."
    else:
        found["no_setup"] = "No scan before it listed this coin, side and stop."
    causes = [c for c in CONCLUSION if c in found]
    # what was wrong with the trade itself comes first; these three say how it was chosen, not why it lost
    main = next((c for c in causes if c not in ("weak", "crowd", "no_setup")), None)
    return {"causes": causes, "wrong": [found[c] for c in causes], "improve": [FIX[c] for c in causes],
            "conclusion": CONCLUSION[main] if main else
            f"Nothing measured explains it: {'the stop' if v['reason'] == 'stop' else 'its exit rule'} did its job." + (f" {CONCLUSION[causes[0]]}" if causes else "")}


# ── what reviews need from the market ────────────────────────
def _reviews(losses: list[dict[str, Any]], peers: list[dict[str, Any]], now: float,
             errors: dict[str, str]) -> dict[str, dict[str, Any]]:
    """{trade id: review}. Saved once the 24 hours after the exit are over, so only new losses read bars."""
    store = DIR / "reviews.json"
    try:
        done = json.loads(store.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        done = {}
    todo = [t for t in losses if t["id"] not in done]
    crypto = [t for t in todo if t["market"] == "crypto" and not setups.base(t["symbol"]).startswith("BTC")]
    btc: list[tuple[float, float]] = []
    if crypto:
        try:
            rows, _ = broker.bars(BTC, min(t["opened"] for t in crypto) - 3_600, now)
            btc = [(r[0], r[4]) for r in rows]
        except Exception as e:  # noqa: BLE001 - reviews go on without Bitcoin's move
            errors[BTC] = str(e)[:200]
    times = [t for t, _ in btc]

    def btc_at(t: float) -> float | None:
        i = bisect_right(times, t) - 1
        return btc[i][1] if i >= 0 else None

    out, final = {}, {}
    for t in losses:
        if t["id"] in done:
            out[t["id"]] = done[t["id"]]
            continue
        v, whole = closed_view(t, peers, errors), True
        if t["reason"] == "stop":
            until = min(now, t["closed"] + DAY)
            whole = until == t["closed"] + DAY
            try:
                rows, _ = broker.bars(t["symbol"], t["closed"] + 1, until)
                if rows:
                    v["after_r"] = _in_r(t, max(b[2] for b in rows) if t["side"] == "long" else min(b[3] for b in rows))
                    v["after_h"] = (until - t["closed"]) / 3_600
            except Exception as e:  # noqa: BLE001 - reviewed without it, and tried again next time
                errors[t["symbol"]], whole = str(e)[:200], False
        if t in crypto:
            a, b = btc_at(t["opened"]), btc_at(t["closed"])
            if a and b:
                v["btc_pct"] = _dir(t) * 100 * (b / a - 1)
            else:
                whole = False
        out[t["id"]] = review(v)
        if whole and v["best_r"] is not None:
            final[t["id"]] = out[t["id"]]
    if final:
        _write(store, done | final)
    return out


def _walked(x: dict[str, Any], until: float, errors: dict[str, str]) -> tuple[float | None, float | None, float | None]:
    """(last, high, low) of a trade up to a time in the past, read again from its bars."""
    try:
        rows, _ = broker.bars(x["symbol"], x["opened"], until)
    except Exception as e:  # noqa: BLE001 - shown as "No price"
        errors[x["symbol"]] = str(e)[:200]
        return None, None, None
    if not rows:
        return None, None, None
    p = {**{k: x[k] for k in ("opened", "type", "entry")}, "high": x["entry"], "low": x["entry"]}
    for bar in rows:
        broker._track(p, bar)
    return rows[-1][4], p["high"], p["low"]


def closed_view(t: dict[str, Any], peers: list[dict[str, Any]], errors: dict[str, str]) -> dict[str, Any]:
    high, low = t.get("high"), t.get("low")
    if high is None:  # closed before the ledger kept them
        _, high, low = _walked(t, t["closed"] - 1, errors)
        if high is not None:
            high, low = max(high, t["exit"]), min(low, t["exit"])
    v = _view(t, high, low, peers)
    costs = t["entry_fee"] + t["exit_fee"] + t["funding"]
    return v | {"exit": t["exit"], "closed": t["closed"], "reason": t["reason"], "detail": t.get("detail"), "pnl": t["pnl"], "r": t["r"],
                "held": t["closed"] - t["opened"], "cost_r": costs / t["risk"] if t["risk"] else None,
                "steps": None if t.get("exits") else exit_steps(_evidence(t), v["best_r"]), "after_r": None, "after_h": None, "btc_pct": None,
                "review": None}


# ── strategies ───────────────────────────────────────────────
def _result_market(symbol: str) -> str | None:
    """The market of a saved result: a symbol, or a batch's name ("Binance top 40 · 40 stocks")."""
    if ":" in symbol:
        return riskmod.market_of(symbol)
    up = symbol.upper()
    return next((m for m, words in (("crypto", ("BINANCE", "BYBIT")), ("idx", ("IDX", "LQ45")), ("us", ("NASDAQ", "S&P")))
                 if any(w in up for w in words)), None)


def backtest_of(grades: list[dict[str, Any]], spec: str, market: str, tf: str | None) -> dict[str, Any] | None:
    """The strategy's backtest with the most trades on this market and timeframe. Never another market's: a strategy
    that made money on SPY says nothing about coins. Nor a tuned result: its settings are not the file's."""
    rows = next((g["results"] for g in grades if g["spec"] == spec), [])
    rows = [r for r in rows if "-tuned__" not in str(r.get("id")) and r.get("expectancy_r") is not None and _result_market(str(r["symbol"])) == market and r.get("tf") == tf]
    best = max(rows, key=lambda r: r["trades"] or 0, default=None)
    return best and {k: best.get(k) for k in ("id", "symbol", "tf", "expectancy_r", "trades", "grade")}


def strategy_file(spec: str) -> dict[str, Any]:
    """What the brief says about a strategy file: status and the comment after it (why it was retired), summary, time
    stop. `exists` is False for one deleted since."""
    try:
        text = (ROOT / spec).read_text(encoding="utf-8")
        raw = yaml.safe_load(text) or {}
        node = next((v for k, v in yaml.compose(text).value if k.value == "status"), None)
        line = text.splitlines()[node.end_mark.line][node.end_mark.column:] if node else ""
    except Exception:  # noqa: BLE001 - deleted, or no longer readable
        return {"exists": False, "status": None, "status_note": None, "summary": None, "bars": None}
    try:
        bars = int(float((raw.get("exit") or {}).get("time_stop_bars") or 0)) or None
    except (TypeError, ValueError):
        bars = None
    return {"exists": True, "status": raw.get("status"), "status_note": line.partition("#")[2].strip() or None,
            "summary": raw.get("summary"), "bars": bars}


def hold_limit(bars: int | None, tf: str | None, market: str) -> float | None:
    """A strategy's time stop in seconds. Crypto only: it trades around the clock. Stock bars skip nights and holidays."""
    return bars * TF_SECONDS[tf] if bars and market == "crypto" and tf in TF_SECONDS else None


def stats(trades: list[dict[str, Any]]) -> dict[str, Any]:
    rs = [t["r"] for t in trades if t["r"] is not None]
    won, lost = sum(r for r in rs if r > 0), -sum(r for r in rs if r < 0)
    wins = sum(t["pnl"] > 0 for t in trades)
    return {"closed": len(trades), "wins": wins, "losses": sum(t["pnl"] < 0 for t in trades),
            "win_pct": 100 * wins / len(trades) if trades else None, "net_r": sum(rs),
            "avg_r": sum(rs) / len(rs) if rs else None, "profit_factor": won / lost if lost else None}


def judge(s: dict[str, Any], days: int, age: float, bt: dict[str, Any] | None, gates: dict[str, Any]) -> tuple[str, str]:
    """(verdict, why) for a strategy's whole forward test: waiting, losing, early, below_backtest, no_backtest, passed."""
    n, avg = s["closed"], s["avg_r"]
    if not n or avg is None:
        return "waiting", "No trade has closed yet."
    if avg < 0 and n >= LOSING_TRADES and days >= LOSING_DAYS:
        return "losing", f"It keeps losing: {avg:+.2f}R a trade over {n} closed trades, entered on {days} different days."
    need_n, need_d = int(gates["min_trades"]), int(gates["min_days"])
    if n < need_n or age < need_d:
        more = (f" Losing so far, but that takes {LOSING_TRADES} trades entered on {LOSING_DAYS} different days to call "
                f"(now {n} on {days}).") if avg < 0 else ""
        trades = f"{n} of {need_n} closed trades" if n < need_n else f"{n} closed trades"
        since = f"only {int(age)} of {need_d} days" if age < need_d else f"{int(age)} days"
        return "early", f"Too early to judge: {trades}, {since}.{more}"
    if bt is None:
        return "no_backtest", f"{avg:+.2f}R a trade, but it has no backtest on this market and timeframe to compare with."
    gap, most = bt["expectancy_r"] - avg, float(gates["max_expectancy_gap_r"])
    if gap > most:
        return "below_backtest", f"{avg:+.2f}R a trade, {gap:.2f}R below its backtest ({bt['expectancy_r']:+.2f}R). The limit is {most:g}R."
    return "passed", f"Passes the forward-test gates: {avg:+.2f}R a trade, against {bt['expectancy_r']:+.2f}R in its backtest."


def fills(filled: int, ended: list[dict[str, Any]], net_r: float, closed: int) -> dict[str, Any]:
    """How a strategy's Screener limit orders (or its buy stops, `stop_fills`) ended. `per_order_r` counts each unfilled one as 0R, so a good average on
    the few that filled cannot hide the rest. Cancelled orders are counted, but not as a result: that was your choice.
    The bot's own cancels (`dropped`: the plan left its scan) are its rule, so they count as unfilled."""
    n = Counter(u["reason"] for u in ended)
    missed = n["expired"] + n["target"] + n["dropped"]
    return {"filled": filled, "expired": n["expired"], "target": n["target"], "cancelled": n["cancelled"], "dropped": n["dropped"],
            "fill_pct": 100 * filled / (filled + missed) if filled + missed else None,
            "per_order_r": net_r / (closed + missed) if closed + missed else None}


def _strategies(closed: list[dict[str, Any]], opened: list[dict[str, Any]], open_r: dict[str, float | None],
                reviews: dict[str, dict[str, Any]], until: float, unfilled: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from lemma.backtest import grade
    gates = (yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")) or {})["forward_test_gates"]
    grades = grade.kept_grades()  # seconds of reading saved tests, only when one of them changed
    groups: dict[tuple[str, str, str], dict[str, list[dict[str, Any]]]] = {}
    for kind, xs in (("closed", closed), ("open", opened), ("unfilled", unfilled)):
        for x in xs:
            if su := _evidence(x):
                groups.setdefault((su["spec"], x["market"], _order(x)), {"closed": [], "open": [], "unfilled": []})[kind].append(x)
    out = []
    for (spec, market, order), g in groups.items():
        both = g["closed"] + g["open"]
        su = (both or g["unfilled"])[-1]["setup"]
        s, info = stats(g["closed"]), strategy_file(spec)
        days = len({today.day_of(t["opened"]) for t in g["closed"]})
        is_limit, levels_only = order == "limit", spec.startswith(limits.SPEC)
        # every backtest enters at market when the entry fires: neither limit nor near-miss entries have one
        bt = None if order != "market" else backtest_of(grades, spec, market, su["tf"])
        first = min([x["opened"] for x in both] + [u["created"] for u in g["unfilled"]])
        verdict, text = judge(s, days, (until - first) / DAY, bt, gates)
        fill = None
        if is_limit:
            fill = fills(sum(1 for x in both if x["setup"].get("order") == "limit"), g["unfilled"],
                         sum(t["r"] or 0 for t in g["closed"] if t["setup"].get("order") == "limit"),
                         sum(1 for t in g["closed"] if t["setup"].get("order") == "limit"))
            if verdict == "no_backtest":
                text = f"{s['avg_r']:+.2f}R a trade, but no backtest covers limit entries, so there is nothing to compare with."
        if order == "near_miss" and verdict == "no_backtest":
            text = f"{s['avg_r']:+.2f}R a trade, but no backtest covers entries before the strategy fires, so there is nothing to compare with."
        # a strategy entered on a buy stop (D-165): its orders that ran out are no trade, in the backtest too, so the
        # verdict above is unchanged; this only says how many filled
        stops = [x for x in both if x.get("type") == "stop"]
        stop_fill = None
        if not is_limit and (stops or g["unfilled"]):
            done = [t for t in g["closed"] if t.get("type") == "stop"]
            stop_fill = fills(len(stops), g["unfilled"], sum(t["r"] or 0 for t in done), len(done))
        losses = [reviews[t["id"]] for t in g["closed"] if t["id"] in reviews]
        causes = [{"id": c, "text": CAUSE[c], "n": n, "fix": FIX[c]}
                  for c, n in Counter(c for rv in losses for c in rv["causes"]).most_common(5)]
        retired = info["status"] in ("rejected", "retired")
        bt_text = f"; its backtest made {bt['expectancy_r']:+.2f}R a trade ({bt['symbol']}, {bt['trades']} trades)" if bt else ""
        ask = None
        # never for limit or near-miss trades: Improve would rework a strategy whose own entries may be fine
        if verdict in ("losing", "below_backtest") and info["exists"] and order == "market":
            ask = (f"This comes from its paper forward test on {market}, {su['tf']}: {s['closed']} closed trades entered on "
                   f"{days} different days, {s['win_pct']:.0f}% won, {s['avg_r']:+.2f}R a trade after costs{bt_text}. "
                   + (f"Causes counted in its {len(losses)} reviewed losses: " + ", ".join(f"{c['text']} {c['n']}" for c in causes)
                      + ". Ideas to backtest, not findings: " + " ".join(c["fix"] for c in causes[:3]) if causes else ""))
        out.append({"spec": spec, "name": su["strategy"], "order": order, "fills": fill, "stop_fills": stop_fill,
                    "levels_only": levels_only,
                    "market": market, "tf": su["tf"], "grade": su["strategy_grade"],
                    "exists": info["exists"], "status": info["status"], "retired": retired,
                    "status_note": info["status_note"] if retired else None, "summary": info["summary"],
                    **s, "days": days, "open": len(g["open"]),
                    "open_r": sum(open_r.get(x["id"]) or 0 for x in g["open"]), "backtest": bt,
                    "verdict": verdict, "why": text, "causes": causes, "request": ask})
    order = ("losing", "below_backtest", "no_backtest", "early", "waiting", "passed")
    return sorted(out, key=lambda s: (order.index(s["verdict"]), -(s["closed"] + s["open"])))


# ── the brief ────────────────────────────────────────────────
def _attention(opened: list[dict[str, Any]], strategies: list[dict[str, Any]]) -> list[str]:
    """What needs a decision, worst first."""
    out = [f"{s['name']}: {s['why']} Improve it below, or stop trading it." for s in strategies if s["request"]]
    out += [f"{s['name']}, limit entries: {s['why']} Stop placing them, or change the limit rule."
            for s in strategies if s["order"] == "limit" and s["verdict"] == "losing"]
    for s in strategies:
        if s["retired"] and s["open"]:
            note = f" Why it was retired: {s['status_note']}" if s["status_note"] else ""
            out.append(f"{s['open']} of {len(opened)} open positions come from {s['name']}, a retired strategy.{note}")
    big = max((v for v in opened if v["crowd"] >= CROWD), key=lambda v: v["crowd"], default=None)
    if big:
        out.append(f"{big['crowd'] + 1} {big['setup']['strategy']} {big['side']}s were opened within 30 minutes of "
                   f"{setups.base(big['symbol'])}. They are likely to win or lose together, so count them as one bet.")
    for status, text in (("Overdue", "past their strategy's time limit: close them by hand to follow the strategy"),
                         ("Near stop", "within 0.3R of their stop")):
        names = [setups.base(v["symbol"]) for v in opened if v["status"] == status]
        if names:
            out.append(f"{len(names)} open {'position is' if len(names) == 1 else 'positions are'} "
                       f"{text if len(names) > 1 else text.replace('their', 'its').replace('them', 'it')}: {', '.join(names[:8])}"
                       f"{f' and {len(names) - 8} more' if len(names) > 8 else ''}.")
    unknown = sum(1 for v in opened if not v["setup"] or v["setup"]["how"] not in EVIDENCE)
    if unknown:
        out.append(f"{unknown} open {'position has' if unknown == 1 else 'positions have'} no certain setup, so "
                   f"{'it does' if unknown == 1 else 'they do'} not count for any strategy. The Screener's Paper button saves the setup.")
    return out


def build(period: str, key: str, now: float | None = None, path: Path = broker.STORE) -> dict[str, Any]:
    now = time.time() if now is None else now
    start, end = window(period, key)
    if start > now:
        raise ValueError("That period has not started yet.")
    snap = broker.snapshot(now, path)
    state, snap = hand.join(broker.load(path), snap, now, path)  # Rassam's own trades too (D-205)
    errors = dict(snap["errors"])
    until, trades = min(end, now), state["trades"]
    peers = [*state["positions"], *trades]
    closed_so_far = [t for t in trades if t["closed"] < until]
    closed = [t for t in closed_so_far if t["closed"] >= start]
    opened = [x for x in peers if x["opened"] < until and x.get("closed", until) >= until]
    marks = {p["id"]: p["last"] for p in snap["positions"]}
    files: dict[str, dict[str, Any]] = {}

    open_views = []
    for x in opened:
        if x.get("closed") or now - until > FRESH:  # a past period: how the trade stood at its end, not now
            last, high, low = _walked(x, until, errors)
        else:
            last, high, low = marks.get(x["id"]), x.get("high"), x.get("low")
        v = _view(x, high, low, [p for p in peers if p["opened"] < until])
        then = _at(x, until)
        v["parts"] = then["parts"]
        pnl = None if last is None else (_dir(x) * then["qty"] * (last - x["entry"]) - x["entry_fee"] + then["banked"])
        su = _evidence(x)
        bars = files.setdefault(su["spec"], strategy_file(su["spec"]))["bars"] if su else None
        v |= {"last": last, "pnl": pnl, "r": pnl / x["risk"] if pnl is not None and x["risk"] else None,
              "held": until - x["opened"], "limit": hold_limit(bars, su["tf"], x["market"]) if su else None,
              "to_stop_r": None, "to_target_r": None, "steps": None if x.get("exits") else exit_steps(su, v["best_r"])}
        if v["r"] is not None:
            v["to_stop_r"] = _in_r(x, last) - _in_r(x, x["stop"])
            v["to_target_r"] = None if x["target"] is None else _in_r(x, x["target"]) - _in_r(x, last)
        v["status"], v["advice"] = assess(v)
        open_views.append(v)
    open_views.sort(key=lambda v: (v["r"] is None, v["r"] or 0))

    reviews = _reviews([t for t in closed_so_far if t["pnl"] < 0], peers, now, errors)
    closed_views = [closed_view(t, peers, errors) | {"review": reviews.get(t["id"])} for t in closed]
    closed_views.sort(key=lambda v: -v["closed"])
    ended = [u for u in state["unfilled"] if u["ended"] < until]
    strategies = _strategies(closed_so_far, opened, {v["id"]: v["r"] for v in open_views}, reviews, until, ended)
    missed = [{k: u.get(k) for k in ("id", "symbol", "market", "side", "price", "stop", "target", "created", "ended", "reason")}
              | {"strategy": (u.get("setup") or {}).get("strategy"), "level": (u.get("setup") or {}).get("level")}
              for u in sorted(ended, key=lambda u: -u["ended"]) if u["ended"] >= start]

    s = stats(closed)
    open_r = sum(v["r"] or 0 for v in open_views)
    money = []
    for m, a in sorted(state["accounts"].items()):
        open_pnl = sum(v["pnl"] or 0 for v in open_views if v["market"] == m)
        banked = a["realized"] - sum(t["pnl"] for t in trades if t["market"] == m and t["closed"] >= until)
        money.append({"market": m, "currency": snap["accounts"][m]["currency"], "start": a["start"],
                      "equity": a["start"] + banked + open_pnl, "open_pnl": open_pnl,
                      "pnl": sum(t["pnl"] for t in closed if t["market"] == m)})
    held = (f"{len(opened)} open {'position is' if len(opened) == 1 else 'positions are'} at {open_r:+.1f}R"
            f"{' together' if len(opened) > 1 else ''}." if opened else "Nothing is open.")
    head = (f"{s['closed']} {'trade' if s['closed'] == 1 else 'trades'} closed for {s['net_r']:+.1f}R: "
            f"{s['wins']} won, {s['losses']} lost. {held}" if closed else f"No trade closed. {held}")
    per_day: Counter[str] = Counter()
    for t in closed:
        per_day[today.day_of(t["closed"])] += t["r"] or 0
    n_days = round((end - start) / DAY)
    return sanitize({
        "period": period, "key": key, "start": start, "end": end, "as_of": until, "made": now, "final": end <= now,
        "timezone": str(today._tz()), "headline": head, "attention": _attention(open_views, strategies),
        "summary": s | {"open": len(opened), "open_r": open_r, "money": money,
                        "opened": sum(1 for x in peers if start <= x["opened"] < until)},
        "days": [{"day": d, "r": per_day.get(d)} for d in (today.day_of(start + DAY * i + DAY / 2) for i in range(n_days))],
        "strategies": strategies, "open": open_views, "closed": closed_views, "unfilled": missed, "errors": errors,
        "rules": {"losing_trades": LOSING_TRADES, "losing_days": LOSING_DAYS}})


# ── saved briefs ─────────────────────────────────────────────
def _write(p: Path, data: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)


def _file(period: str, key: str) -> Path:
    window(period, key)  # refuses anything that is not a date, so a key can never name another file
    return DIR / f"{period}-{key}.json"


def saved() -> list[dict[str, Any]]:
    """Finished briefs, newest first."""
    out = []
    for p in DIR.glob("*-*.json"):
        try:
            b = json.loads(p.read_text(encoding="utf-8"))
            out.append({k: b[k] for k in ("period", "key", "start", "end")}
                       | {k: b["summary"][k] for k in ("closed", "net_r", "open")})
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return sorted(out, key=lambda b: (-b["end"], b["period"]))


def get(period: str, key: str | None = None, refresh: bool = False, now: float | None = None) -> dict[str, Any] | None:
    """One brief: the saved one for a finished period, worked out (and kept for two minutes) for the running one. None
    when no paper trade was open in the period."""
    now = time.time() if now is None else now
    if period not in PERIODS:
        raise ValueError("The period is day or week.")
    key = key or key_for(period, now)
    (start, end), p = window(period, key), _file(period, key)
    if end <= now and p.exists():  # before the lock: a finished brief never waits for one being made
        return json.loads(p.read_text(encoding="utf-8"))
    with _lock:
        if end <= now and p.exists():  # made while this one waited
            return json.loads(p.read_text(encoding="utf-8"))
        at, made = _live.get((period, key), (0.0, None))
        if made and not refresh and now - at < CACHE_S:
            return made
        if start <= now and not any(_active(broker.load(p), start, min(end, now)) for p in (broker.STORE, hand.STORE)):
            return None
        out = build(period, key, now)
        if out["final"]:
            _write(p, out)
        else:
            for k in [k for k in _live if k[0] == period]:  # only the running day and the running week are worth keeping
                del _live[k]
            _live[(period, key)] = (now, out)
        return out


def latest(period: str = "day") -> dict[str, Any] | None:
    """The newest finished brief, else the running period's (the bots' `fwd.brief` tool)."""
    done = next((b for b in saved() if b["period"] == period), None)
    return get(period, done["key"] if done else None)


def tick(now: float | None = None) -> list[str]:
    """Write every finished day of the last week, and the last finished week, that has trades and no brief yet."""
    now = time.time() if now is None else now
    keys = [("day", key_for("day", now - DAY * i)) for i in range(1, 8)] + [("week", key_for("week", now - DAY * 7))]
    out = []
    for period, key in keys:
        if window(period, key)[1] <= now and not _file(period, key).exists() and get(period, key, now=now):
            out.append(f"{period} {key}")
    return out


def _loop() -> None:
    while True:
        try:
            for name in tick():
                log.info("forward-test brief written: %s", name)
        except Exception:
            log.exception("forward-test brief failed")
        time.sleep(300)


def start() -> None:
    global _started
    if _started or os.environ.get("LEMMA_NO_SCHEDULER"):
        return
    _started = True
    threading.Thread(target=_loop, name="forward-brief", daemon=True).start()
