"""The forward-testing bot: while it plays, it scans crypto every 30 or 60 minutes and opens paper trades (D-124).

Rassam, 2026-11-29: "every hour or 30 minutes searches for coins intraday/swing using the screener bot", "played and
paused anytime", "have an agent that hand selects multiple (not all) coins, a lot of them, then run it through the risk
positioner (if high confluence and ur confident in the trade, put a bigger position)".

One check:
1. Scan: every check runs a new Screener scan (the Scan setups scan) for each chosen kind, one at a time (Rassam,
   2026-11-29: "always run the screener bot every 30m-1h when choosing coins to papertrade"). Coins never come from an
   earlier scan: a scan already running is left to finish first, and a kind whose scan fails gives no coins.
   A crypto check also starts early, at the first hourly open 5 minutes or more after a new Binance delisting notice
   (notice_due, round 15 W3): the short's tested entry; waiting for the next check cost -0.36R a trade on validation.
   Then the bot cancels its own pending limit orders whose plan left the scan (Rassam, 2026-12-04: "cancel when the
   setup drops out of the scan"): the coin was planned again, without that side. Its orders only, never Rassam's.
2. Candidates: setups whose full entry fired, at 2R or more, on a coin with no position or order. Each setup (coin,
   strategy, side, candle) is offered to the agent once: offering the rest again each check would end up taking them all.
   Limit plans too (Rassam, 2026-12-01: "allow it to run limit positions", D-133): each kind's best `limit_offer` per
   candle. No strategy is behind them. Intraday ones are off since 2026-12-07 (D-175): they lose in every cell of
   round 10. Swing ones are off since 2026-12-22 (D-209). `limit_offer` takes one number, or a number for each kind.
3. Pick: agents/screener/subagents/forward-picker.md, one small Claude call, and none when there is no new candidate.
   Its answer is checked here: known ids only, one pick a coin, at most `pick_share` of the candidates.
4. Size: the lower of the confluence tier (counted here, out of 7) and the agent's confidence sets the risk % at the
   stop. risk.plan() caps it at config/risk.yaml's risk_per_trade_pct, which no agent can raise. Limit plans always
   get the smallest size. Crypto Listing Decay Short skips the agent and the tiers: every signal at 1% (FLAT, D-177);
   Crypto Delisting Notice Short too, at 0.25% until its forward test passes (FLAT since round 15, so the picker can no
   longer decline it; RISK_CAP still caps it should it ever reach the picker, D-177). A strategy with
   `paper_route: {since: …}` in its YAML is an unpassed forward test (D-188): every signal at config/risk.yaml's
   paper_route.risk_pct, outside the agent, until that block's kill rule stops it.
5. Place: paper market orders through the broker, at the strategy's own stop and target, and limit orders at their
   plan's prices until they expire. The forward-test brief judges limit trades apart, unfilled ones as 0R.
   A setup whose strategy enters on a buy stop (entry.stop, D-165) becomes that stop order: the broker reads it from
   the plan, holds it for the strategy's sessions and drops it unfilled after them, as the backtest does.
6. Manage: the broker walks every open bot trade with a target whose strategy has no exits of its own through
   config/screener.yaml forward_bot.protect (a third off at +1R, break-even at +1R, +1R locked at +2R; D-135, D-137),
   from the prices after it took the trade on. Trend trades without a target keep their own stop (D-136).
   Early exits (early.py, 2026-12-10): each bot's settings has a switch, on by default, for the rules in
   config/screener.yaml forward_bot.early that close a trade before its stop. None has passed its test yet, so none runs.
Each check keeps what every scan did: coins, strategies, setups that fired and why some were left out, and limit plans.
The crypto brief's verdicts are recorded on each check and trade but never pick or size one: they showed no edge
(vault: 2026-11-29 Crypto brief bull or bear check). Forward results can show whether agreeing with it helps.

An IDX bot runs beside it (Rassam, 2026-12-05: "a separate paper wallet for only ihsg idx stocks on chart. same thing
as the crypto forward test one, just idx stocks. intraday and swing"): the same steps on IDX scans, in the ledger's IDX
account (Rp 100m), with its own play/pause, schedule, checks and picker (forward-picker-idx.md). Its differences: no
minimum reward:risk (Rassam's answer, 2026-12-05; forward_bot.idx in config/screener.yaml), long only (the scan lists only
longs), no limit plans and no market read (the crypto scan and brief make those), and checks only on weekdays 09:00 to
17:00 Jakarta, when IDX bars can be new. Since 2026-12-13 (Rassam: "improve idx forward test to all ihsg stocks and
picks") its scans cover every IDX stock (scan.py) and two IDX keys change steps 2 and 3:
- take_all: every candidate is taken. The agent only rates each one; its confidence still sets the size, and one it
  leaves out is taken at the low size. One trade a stock still holds.
- near_miss: the scan's rows that have not fired, the ones the Brief lists as picks still setting up, are candidates
  too: each stock's first row in scan order, only for stocks with no setup that fired. Bought at market at the low
  size (even when the strategy enters on a buy stop), marked `near_miss` in the setup, and judged apart in the
  forward-test brief. They never count for the strategy, its paper route or a FLAT rule.

It starts paused: Play is Rassam's go for the AI calls. Pause is read again before every order, so it stops a check that
is already running; open positions keep their stops and targets. State is on disk, so a restart carries on. `make api`
and the Mac app share it under a file lock. A check cut off while picking or placing is closed, never repeated.
Paper only: nothing here reaches an exchange.
"""

from __future__ import annotations

import contextlib
import json
import logging
import math
import os
import re
import subprocess
import threading
import time
import uuid
from collections import Counter
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta
from datetime import time as clock
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from lemma.core import fcntl_compat as fcntl  # Windows too (D-203)
from lemma.core.registry import split_frontmatter
from lemma.data import regime
from lemma.forwardtest import broker, early, setups
from lemma.portfolio import risk as riskmod
from lemma.screener import limits, scan
from lemma.screener.hunt import asset

log = logging.getLogger(__name__)
_shown = threading.local()  # past_broken: the account files that could not be used, and the last one read
BROKEN = "Its account file could not be read"
ROOT = broker.ROOT
DIR = ROOT / "data" / "portfolio" / "forward-bot"
LEDGER = broker.STORE
PICKER = ROOT / "agents" / "screener" / "subagents" / "forward-picker.md"
PICKER_IDX = PICKER.with_name("forward-picker-idx.md")
MARKETS = ("crypto", "idx")
NAME = {"crypto": "crypto", "idx": "IDX"}
KL = ZoneInfo("Asia/Kuala_Lumpur")
JKT = ZoneInfo("Asia/Jakarta")
IDX_HOURS = (9, 17)       # Jakarta: session 1 opens at 09:00, and by 17:00 the last 1h bar and the day's bar have closed
TICK = 15                 # seconds between looks
READ_AGE_H = 26           # the daily crypto brief, with a little room for a late one
EVERY = (30, 60)
KINDS = ("intraday", "swing")
LEVELS = ("low", "medium", "high")
KEEP_RUNS, KEEP_JUDGED = 20, 5_000
CHECKS = {"trend": "Trend", "structure": "Structure", "volume": "Volume", "level": "At a key level",
          "relative_strength": "Relative strength", "volatility": "Normal volatility"}
DEFAULTS: dict[str, Any] = {"running": False, "every_min": 60, "kinds": list(KINDS), "played": 0.0,
                            "early": True, "early_rules": {}}  # early exits on by default (Rassam, 2026-12-10)
# Every signal of these strategies is taken at this risk %, outside the picker and the size tiers (D-177, open call 2,
# recommended): the forward test then measures the rule as it was tested (all 239 holdout signals at 1%).
FLAT = {"strategies/crypto-listing-decay-short.yaml": 1.0,
        "strategies/crypto-delisting-notice-short.yaml": 0.25}  # round 15 W3: every signal, as tested
# Risk % caps until the strategy's forward test passes (D-177, open call 1, recommended): at 0.5% the 95th-percentile
# drawdown with the edge halved was 30.1%, at 0.25% 16.3%.
RISK_CAP = {"strategies/crypto-delisting-notice-short.yaml": 0.25}
_started = False


# ── paper route (D-188) ──────────────────────────────────────
def route(spec: str | None, root: Path = ROOT) -> str | None:
    """The date a strategy joined the paper route (its YAML's `paper_route.since`), or None when it is not on it."""
    path = root / spec if spec and spec.endswith(".yaml") else None
    if path is None or not path.is_file():
        return None
    since = ((yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("paper_route") or {}).get("since")
    return str(since) if since else None


def proven(spec: str | None, root: Path = ROOT) -> bool:
    """May the bot trade it (D-211)? Its YAML says forward-testing or live, or it is a deliberate paper test: FLAT or
    the paper route. Anything else is still being tested, and the forward test must not fill up with it."""
    if spec in FLAT or route(spec, root):
        return True
    path = root / spec if spec and spec.endswith(".yaml") else None
    if path is None or not path.is_file():
        return False
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("status") in ("forward-testing", "live")


def route_record(spec: str, since: str, ledger: dict[str, Any]) -> dict[str, Any]:
    """Its closed paper trades opened on or after `since`, and the verdict of config/risk.yaml's paper_route rule:
    killed (stop taking signals), promote (flag for Rassam, never automatic) or running."""
    rule = riskmod._config()[1]["paper_route"]
    t0 = datetime.fromisoformat(since).replace(tzinfo=ZoneInfo("UTC")).timestamp()
    rs = [float(x.get("r") or 0) for x in ledger["trades"]  # a near-miss is not the strategy's own trade
          if (x.get("setup") or {}).get("spec") == spec and not x["setup"].get("near_miss")
          and float(x.get("opened") or 0) >= t0]
    n, total = len(rs), sum(rs)
    mean = total / n if n else 0.0
    killed = total <= rule["kill_total_r"] or (n >= rule["kill_after_trades"] and mean < rule["kill_mean_r"])
    promote = n >= rule["promote_after_trades"] and mean >= rule["promote_mean_r"]
    return {"trades": n, "total_r": round(total, 2), "mean_r": round(mean, 3),
            "state": "killed" if killed else "promote" if promote else "running", "risk_pct": float(rule["risk_pct"])}


# ── files ────────────────────────────────────────────────────
def _dir(market: str = "crypto") -> Path:
    """Each market's bot keeps its own settings, checks and lock; the crypto bot's stay where they always were."""
    if market not in MARKETS:
        raise ValueError(f"The forward bot runs on {' or '.join(MARKETS)}, not {market!r}.")
    return DIR if market == "crypto" else DIR.with_name(f"{DIR.name}-{market}")


def _read(name: str, default: dict[str, Any], market: str = "crypto") -> dict[str, Any]:
    broken = getattr(_shown, "broken", None)
    if broken is not None:  # inside `past_broken`
        _shown.last = (market, name)
        if _shown.last in broken:
            return {**default, "error": broken[_shown.last]}
    try:
        data = json.loads((_dir(market) / name).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return dict(default)
    except (OSError, ValueError):
        if name in ("settings.json", "state.json"):  # these rebuild themselves
            return dict(default)
        raise  # an account: read as blank, the next tick would write the blank one over it
    return {**default, **data} if isinstance(data, dict) else dict(default)


def _write(name: str, data: dict[str, Any], market: str = "crypto") -> None:
    d = _dir(market)
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f"{name}.{uuid.uuid4().hex[:8]}.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, d / name)


def past_broken(status: Callable[[], Any]) -> Any:
    """status() for the screen. An account file it fails on is read as a blank account with the reason as its `error`, so
    one broken file is one row with an error and not a page that does not load. Never for a tick: that would write the
    blank account over the real one."""
    broken: dict[tuple[str, str], str] = {}
    _shown.broken, _shown.last = broken, None
    try:
        while True:
            try:
                return status()
            except Exception as e:  # shown on the account's row
                if _shown.last is None or _shown.last in broken:
                    raise
                broken[_shown.last] = f"{BROKEN} ({type(e).__name__}: {str(e)[:100]})"
    finally:
        _shown.broken = None


@contextlib.contextmanager
def _lock(market: str = "crypto") -> Iterator[bool]:
    d = _dir(market)
    d.mkdir(parents=True, exist_ok=True)
    with (d / ".lock").open("w") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False
            return
        yield True  # closing the file releases it


def config() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8"))["forward_bot"]


def config_for(market: str) -> dict[str, Any]:
    """The bot's rules for a market: forward_bot, with that market's own block (forward_bot.idx) on top."""
    cfg = config()
    return cfg if market == "crypto" else {**cfg, **(cfg.get(market) or {})}


def limit_offer(cfg: dict[str, Any], kind: str) -> int:
    """How many limit plans of this kind a candle may offer: one number for every kind, or a number for each kind
    (a kind left out gets none)."""
    n = cfg["limit_offer"]
    return int(n.get(kind, 0) if isinstance(n, dict) else n)


def cap() -> float:
    return float(riskmod._config()[1]["account"]["risk_per_trade_pct"])


# ── play, pause and the schedule ─────────────────────────────
def settings(market: str = "crypto") -> dict[str, Any]:
    return _read("settings.json", DEFAULTS, market)


def save_settings(running: bool | None = None, every_min: int | None = None, kinds: list[str] | None = None,
                  now: float | None = None, market: str = "crypto", early: bool | None = None,
                  early_rules: dict[str, bool] | None = None) -> dict[str, Any]:
    """Change only what is given. Pressing Play makes the first check due at once (IDX: at its next open hour).
    `early`: the early-exit switch; `early_rules`: {rule: on}, only rules forward_bot.early runs in this market.
    Raises ValueError on bad input."""
    s = settings(market)
    if early is not None:
        s["early"] = bool(early)
    if early_rules is not None:
        known = early_rules_of(market)
        if bad := [k for k in early_rules if k not in known]:
            raise ValueError(f"No early rule {', '.join(bad)} runs on the {NAME[market]} bot.")
        s["early_rules"] = {**(s.get("early_rules") or {}), **{k: bool(v) for k, v in early_rules.items()}}
    if every_min is not None:
        if every_min not in EVERY:
            raise ValueError("The bot checks every 30 or 60 minutes.")
        s["every_min"] = every_min
    if kinds is not None:
        kinds = [k for k in KINDS if k in kinds]
        if not kinds:
            raise ValueError("Keep intraday or swing on.")
        s["kinds"] = kinds
    if running is not None:
        if running and not s["running"]:
            s["played"] = time.time() if now is None else now
        s["running"] = running
    _write("settings.json", s, market)
    return s


def early_rules_of(market: str) -> dict[str, list[str]]:
    """{rule: the trade groups it runs on} in config/screener.yaml forward_bot.early for this market."""
    out: dict[str, list[str]] = {}
    for g, rules in ((broker.early_cfg() or {}).get(market) or {}).items():
        for r in rules or {}:
            out.setdefault(r, []).append(g)
    return out


def idx_open_at(t: float) -> float:
    """`t` when it falls on a weekday between IDX_HOURS in Jakarta, else the next weekday's opening hour.
    shortcut: exchange holidays are not known, so a holiday costs scans with no new bars (no AI call: nothing new to
    offer); upgrade with an IDX holiday list if that matters."""
    d = datetime.fromtimestamp(t, JKT)
    if d.weekday() < 5 and IDX_HOURS[0] <= d.hour < IDX_HOURS[1]:
        return t
    day = d.date() + timedelta(days=1 if d.hour >= IDX_HOURS[1] else 0)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return datetime.combine(day, clock(IDX_HOURS[0]), JKT).timestamp()


def due_at(s: dict[str, Any], st: dict[str, Any], market: str = "crypto") -> float:
    last = float(st.get("last") or 0)
    due = s["played"] if last < s["played"] else last + s["every_min"] * 60
    return idx_open_at(due) if market == "idx" else due


def notice_due(last: float, now: float) -> bool:
    """True when a Binance delisting notice's tested entry, the first hourly open 5 minutes or more after it (the
    signal bar of delisting_notice() then closes), fell after the last check. A failed read is False: the regular
    check still comes."""
    from lemma.data import binance_notices
    from lemma.strategies.expr import NOTICE_DELAY
    try:
        times = [t for ts in binance_notices.delistings().values() for t in ts]
    except Exception:
        log.exception("delisting notices unreadable")
        return False
    return any(last < math.ceil((t + NOTICE_DELAY) / 3600) * 3600 <= now for t in times)


# ── confluence and size ──────────────────────────────────────
def market_read() -> dict[str, Any] | None:
    """The daily crypto record's verdicts (not the hourly brief's), or None when there is none from the last day."""
    from lemma.brief import crypto
    b = crypto.latest(READ_AGE_H, closed=True)
    return b and {"btc": b["btc"]["verdict"], "alts": b["alts"]["verdict"], "key": b["key"]}


def confluence(row: dict[str, Any]) -> list[dict[str, Any]]:
    """The 7 points. Reward:risk is not one (a better price is not evidence, D-123), nor is the crypto brief (no edge)."""
    flags = row.get("flags") or {}
    return [{"label": label, "ok": bool(flags.get(k))} for k, label in CHECKS.items()] + [
        {"label": "Strategy graded C or better", "ok": row.get("strategy_grade") in ("A", "B", "C")}]


def size_of(points: int, confidence: str, cfg: dict[str, Any]) -> str:
    """The lower of the two: a confident agent cannot enlarge a weak setup, nor a strong setup an unsure agent."""
    t = cfg["tiers"]
    tier = "high" if points >= t["high"] else "medium" if points >= t["medium"] else "low"
    return min(tier, confidence, key=LEVELS.index)


def risk_for(size: str, cfg: dict[str, Any], spec: str | None = None) -> float:
    """The size tier's risk, never above risk.yaml's cap nor the risk its strategy was tested at (D-138: Donchian v6 passed
    the gates at 0.55%, not 1%). `spec`: the setup's strategy file; limit plans have none."""
    return min(float(cfg["risk_pct"][size]), cap(), tested_risk(spec), RISK_CAP.get(spec or "", math.inf))


def tested_risk(spec: str | None) -> float:
    path = ROOT / spec if spec and spec.endswith(".yaml") else None
    if path is None or not path.is_file():
        return math.inf
    return float(((yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("risk") or {}).get("risk_per_trade_pct",
                                                                                                 math.inf))


# ── candidates ───────────────────────────────────────────────
def key_of(row: dict[str, Any]) -> str:
    return f"{asset(row['symbol'])}|{row['spec']}|{row['side']}|{row.get('bar_time')}"


def why_not(row: dict[str, Any], judged: set[str], held: set[str], cfg: dict[str, Any]) -> str | None:
    """Why a setup that fired is not offered to the agent; None when it is."""
    size = (row.get("size_test") or {}).get("result")
    if row.get("watch_only"):
        return "its strategy failed testing"
    if cfg.get("proven_only") and not proven(row.get("spec")):
        return "its strategy has not passed its tests"
    if size == "failed":
        return "its strategy failed on coins of this size"
    if size == "unavailable":
        return "the coin's size could not be read"
    if (row.get("rr") or 0) < cfg["min_rr"] - 1e-9:
        return f"below {cfg['min_rr']:g}R"
    if asset(row["symbol"]) in held:
        return "the coin already has a trade or order"
    return "already offered on this candle" if key_of(row) in judged else None


def failed(row: dict[str, Any]) -> bool:
    """Its strategy failed testing, failed on coins of this size, or the scan could not tell the size (D-128). The bot
    never picks these, so the agent is never asked about them. Rassam can still open one with the Paper button (D-121)."""
    return bool(row.get("watch_only")) or (row.get("size_test") or {}).get("result") in ("failed", "unavailable")


def why_none(jobs: list[dict[str, Any]], market: str = "crypto") -> str:
    """Why the agent was not called."""
    done = [(str(j["kind"]), j.get("result") or {}) for j in jobs]
    out = ["No new setups to pick from, so the agent was not called."]
    out += [f"No {NAME[market]} {kind} strategy is live." for kind, res in done if not res.get("strategies", True)]
    n = sum(1 for _, res in done for r in res.get("rows") or [] if r.get("fired") and failed(r))
    if n:
        out.append(f"{n} {'setup that fired was' if n == 1 else 'setups that fired were'} left out: the strategy failed "
                   "testing or on coins of that size, or the scan could not tell the coin's size.")
    return " ".join(out)


def candidates(jobs: list[dict[str, Any]], judged: set[str], held: set[str],
               cfg: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
    """(setups that fired, the ones to offer). Each is {key, kind, seen, row, points, order}, best score first.
    With `near_miss` on (IDX), rows that have not fired are offered too (order "near_miss"): each stock's first row in
    scan order, as the Brief lists its picks, and only for a stock with no setup that fired."""
    fired = [(job, r) for job in jobs for r in (job.get("result") or {}).get("rows") or [] if r.get("fired")]
    pairs = [(job, r, "market") for job, r in fired]
    if cfg.get("near_miss"):
        taken = {asset(r["symbol"]) for _, r in fired}
        for job in jobs:
            for r in (job.get("result") or {}).get("rows") or []:
                if not r.get("fired") and (name := asset(r["symbol"])) not in taken:
                    taken.add(name)
                    pairs.append((job, r, "near_miss"))
    out = [{"key": key_of(r), "kind": job["kind"], "seen": job.get("finished") or job["started"], "row": r,
            "points": confluence(r), "order": order}
           for job, r, order in pairs if why_not(r, judged, held, cfg) is None]
    return len(fired), sorted(out, key=lambda c: -(c["row"].get("score") or 0))


def fast_bear() -> bool:
    """BTC more than 15% below its close 30 days ago (data/regime.py, round 14.5, D-190): no new swing limit longs.
    Validation 2022-26: swing longs on those days -0.148R a fill, the book +6.93 pp. No reading: no gate."""
    try:
        return regime.fast_bear_now("crypto")
    except Exception:  # a failed BTC load must not stop the offers
        log.exception("fast bear label failed; swing longs not gated")
        return False


def limit_offers(jobs: list[dict[str, Any]], judged: set[str], held: set[str], cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Each kind's best limit plans (screener/limits.py, every coin, no strategy behind them), in the shape `candidates`
    returns. At most `limit_offer` for each newest candle, counting those already offered: otherwise every check would
    move further down the list until even its worst plans had been offered. One a coin, on its better side; the more
    traded coin wins a tie. Coins whose candles are behind the newest are left out."""
    out: list[dict[str, Any]] = []
    for job in jobs:
        coins = (job.get("result") or {}).get("coins") or []
        newest = max((c["bar_time"] for c in coins), default=None)
        spec = limits.SPEC + job["kind"]
        sides = ("short",) if job["kind"] == "swing" and coins and fast_bear() else ("long", "short")
        seen = [k.split("|") for k in judged]
        offered = {k[0] for k in seen if k[1::2] == [spec, str(newest)]}
        best: dict[str, dict[str, Any]] = {}
        for c in coins:
            name = asset(c["symbol"])
            if c["bar_time"] != newest or name in held or name in offered:
                continue
            for side in sides:
                row = limits.row_for(c, side, job["kind"])
                if row is None or row["rr"] < cfg["min_rr"] - 1e-9:
                    continue
                row |= {"bar_time": newest, "score": c[side]["score"], "price": c["price"], "pump": c.get("pump"),
                        "value_traded": c.get("value_traded")}
                if name not in best or row["score"] > best[name]["row"]["score"]:
                    best[name] = {"key": key_of(row), "kind": job["kind"], "seen": job.get("finished") or job["started"],
                                  "row": row, "points": confluence(row), "order": "limit"}
        ranked = sorted(best.values(), key=lambda c: (-c["row"]["score"], -(c["row"]["value_traded"] or 0)))
        out += ranked[:max(0, limit_offer(cfg, job["kind"]) - len(offered))]
    return out


def dropped(jobs: list[dict[str, Any]], orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The bot's pending limit orders whose plan left these scans: the same kind planned the coin again and that side has
    no plan now. A coin the scan could not plan (too few or unreadable candles) says nothing, so its order keeps waiting;
    a plan at a new price is the same setup, so its order stays at its own price."""
    planned = {(job["kind"], asset(c["symbol"])): c for job in jobs for c in (job.get("result") or {}).get("coins") or []}
    out = []
    for o in orders:
        setup = o.get("setup") or {}  # a hand-placed order may have none
        spec = str(setup.get("spec") or "")
        if o["type"] != "limit" or not setup.get("bot") or not spec.startswith(limits.SPEC):
            continue
        c = planned.get((spec.removeprefix(limits.SPEC), asset(o["symbol"])))
        if c is not None and not c.get(o["side"]):
            out.append(o)
    return out


def scan_report(jobs: list[dict[str, Any]], judged: set[str], held: set[str], cfg: dict[str, Any],
                cands: list[dict[str, Any]], plans: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """What each scan did: coins, strategies, setups that fired and why some were left out, and its limit plans."""
    out = []
    for job in jobs:
        res, kind = job.get("result") or {}, job["kind"]
        fired = [r for r in res.get("rows") or [] if r.get("fired")]
        dropped = Counter(why for r in fired if (why := why_not(r, judged, held, cfg)))
        out.append({"kind": kind, "scanned": res.get("scanned"), "universe": res.get("universe"),
                    "strategies": len(res.get("strategies") or []), "fired": len(fired),
                    "offered": sum(c["kind"] == kind for c in cands), "dropped": dict(dropped),
                    "near_misses": sum(c["kind"] == kind and c["order"] == "near_miss" for c in cands),
                    "plans": sum(bool(c[s]) for c in res.get("coins") or [] for s in ("long", "short")),
                    "plans_offered": sum(c["kind"] == kind for c in plans)})
    return out


def max_picks(n: int, cfg: dict[str, Any]) -> int:
    if cfg.get("take_all"):
        return n
    return min(int(cfg["max_picks"]), max(1, int(n * float(cfg["pick_share"])))) if n else 0


# ── the agent ────────────────────────────────────────────────
def picker(market: str = "crypto") -> tuple[str, str]:
    """(model, prompt) of the market's picking agent, from its own file."""
    meta, prompt = split_frontmatter((PICKER_IDX if market == "idx" else PICKER).read_text(encoding="utf-8"))
    return str(meta["model"]), prompt


def _traded(value: float | None, market: str) -> str:
    if value is None:  # a known 0 is shown: it is the thinnest IDX stock, not an unknown one
        return "volume unknown"
    if market == "idx":
        return f"traded Rp {value / 1e9:.1f}bn a day" if value >= 1e9 else f"traded Rp {value / 1e6:,.0f}m a day"
    return f"24h volume ${value / 1e6:.1f}M"


def question(cands: list[dict[str, Any]], ledger: dict[str, Any], limit: int, market: str = "crypto",
             take_all: bool = False) -> str:
    book = [x["side"] for x in ledger["positions"] + ledger["orders"] if x["market"] == market]
    lines = [f"Rate every one of these {len(cands)}: all of them are taken, and your confidence sets each size."
             if take_all else f"Pick at most {limit} of these {len(cands)}.",
             f"Open {NAME[market]} paper trades and orders: {book.count('long')} long, {book.count('short')} short.", "",
             "Candidates:"]
    for i, c in enumerate(cands, 1):
        r, plan = c["row"], c["row"].get("plan") or {}
        yes = [p["label"] for p in c["points"] if p["ok"]]
        no = [p["label"] for p in c["points"] if not p["ok"]]
        lim = plan["limit"] if c["order"] == "limit" else None
        atr, value = plan.get("atr_pct"), (r if lim else plan).get("value_traded")
        lines.append(" | ".join([
            f"{i}. {setups.base(r['symbol'])} {r['side']} {c['kind']} {r['tf']}",
            f"LIMIT PLAN, untested, no strategy: waits at {lim['entry']:g} ({lim['level']}, "
            f"{abs(lim['entry'] / r['price'] - 1):.1%} away)" if lim else
            f"{r['strategy']} (grade {r.get('strategy_grade') or 'none'}{', watch-only' if r.get('watch_only') else ''})",
            *([(f"NEAR-MISS, untested: its entry has not fired ({r['met']} of {r['total']} conditions hold); "
                "bought at market at the low size")] if c["order"] == "near_miss" else []),
            # its strategy enters on a buy stop (entry.stop): the broker places that order, not a market one
            *([f"buy stop at {plan['entry']:g}, live {plan['entry_stop']['within_bars']} sessions"]
              if not lim and plan.get("entry_stop") and c["order"] != "near_miss" else []),
            f"confluence {len(yes)}/{len(c['points'])}", f"for: {', '.join(yes) or 'none'}",
            f"missing: {', '.join(no) or 'none'}", f"R:R {r['rr']:.1f}", f"risk {r.get('risk')}",
            f"ATR {atr:.1f}%" if atr else "ATR unknown", _traded(value, market),
            *(["PUMP WARNING"] if r.get("pump") else [])]))
    return "\n".join(lines)


def parse(text: str, cands: list[dict[str, Any]], limit: int, cfg: dict[str, Any]) -> tuple[list[dict[str, Any]], str | None]:
    """The agent's picks, checked: known ids, a valid confidence, one a coin, best first, at most `limit`; with
    `take_all`, every candidate. Raises ValueError when the answer is not the JSON it was asked for."""
    data = json.loads(text[text.find("{"):text.rfind("}") + 1])
    if not isinstance(data, dict) or not isinstance(data.get("picks"), list):
        raise ValueError("no list of picks")  # noqa: TRY004 - one error for any unreadable answer; an empty list is fine
    short = lambda v, n: " ".join(str(v or "").split())[:n]

    def pick(c: dict[str, Any], conf: str, why: Any, against: Any) -> dict[str, Any]:
        points = sum(x["ok"] for x in c["points"])
        # nothing has tested limit plans or near-miss entries, so they always get the smallest size
        return {**c, "confidence": conf, "confluence": points,
                "size": "low" if c.get("order") in ("limit", "near_miss") else size_of(points, conf, cfg),
                "why": short(why, 200), "against": short(against, 200)}

    out, rated = [], set()
    for p in data["picks"]:
        i, conf = (p.get("id"), p.get("confidence")) if isinstance(p, dict) else (None, None)
        if type(i) is not int or not 1 <= i <= len(cands) or conf not in LEVELS:
            continue
        rated.add(i)
        out.append(pick(cands[i - 1], conf, p.get("why"), p.get("against")))
    if cfg.get("take_all"):  # the IDX bot takes every candidate: one the agent left out goes in at the low size
        out += [pick(c, "low", "Not rated by the agent; taken at the low size, as the IDX bot takes every setup.", "")
                for i, c in enumerate(cands, 1) if i not in rated]
    out.sort(key=lambda c: (-LEVELS.index(c["size"]), -c["confluence"], -(c["row"].get("score") or 0)))
    coins: set[str] = set()
    best = [c for c in out if not ((b := asset(c["row"]["symbol"])) in coins or coins.add(b))]
    return best[:limit], short(data.get("note"), 300) or None


# ── orders ───────────────────────────────────────────────────
def _order(p: dict[str, Any], run: dict[str, Any], cfg: dict[str, Any]) -> str | None:
    """Place one pick on paper. Returns why it was not placed, or None when it was."""
    row = p["row"]
    record = setups.record(row, p["seen"], p["kind"], "recorded", p["order"]) | {"bot": {
        "run": run["id"], "market": run["market"], **{k: p[k] for k in ("confidence", "confluence", "size", "risk_pct", "why", "against")}}}
    if p["order"] == "near_miss":  # at market even when the strategy enters on a buy stop; brief.py judges it apart
        record |= {"near_miss": True, "plan": {**record["plan"], "entry_stop": None}}
    res = broker.place_setups([{"symbol": row["symbol"], "side": row["side"], "setup": record,
                                "risk_pct": p["risk_pct"]}], path=LEDGER)[0]
    if res["ok"]:
        return None
    return res["error"] or "Failed check: " + ("; ".join(c["label"] for c in res["refused"]) or "unknown")


def _cancel_dropped(jobs: list[dict[str, Any]], market: str = "crypto") -> list[dict[str, Any]]:
    """Cancel every order `dropped` finds, each kept as unfilled with reason `dropped`. Pause stops the rest."""
    out = []
    for o in dropped(jobs, broker.load(LEDGER)["orders"]):
        if not settings(market)["running"]:
            break
        try:
            broker.cancel(o["id"], LEDGER, reason="dropped")
            error = None
        except Exception as e:  # noqa: BLE001 - it filled or ran out first, or the ledger failed: the rest still go
            error = str(e.args[0] if isinstance(e, KeyError) else e)[:200] or type(e).__name__
        out.append({"symbol": o["symbol"], "side": o["side"], "kind": o["setup"]["spec"].removeprefix(limits.SPEC),
                    "price": o["price"], "ok": error is None, "error": error})
    return out


def _shown(p: dict[str, Any], error: str | None) -> dict[str, Any]:
    row = p["row"]
    return {**{k: row.get(k) for k in ("symbol", "side", "strategy", "strategy_grade", "tf", "rr")},
            **{k: p[k] for k in ("kind", "order", "points", "confidence", "confluence", "size", "risk_pct", "why", "against")},
            "price": row["plan"]["limit"]["entry"] if p["order"] == "limit" else None, "confluence_of": len(p["points"]), "watch_only": bool(row.get("watch_only")),
            "ok": error is None, "error": error}


# ── one check ────────────────────────────────────────────────
def _finish(st: dict[str, Any], error: str | None = None, note: str | None = None, market: str = "crypto") -> None:
    run = st.pop("cycle")
    for k in ("stage", "stage_note", "jobs"):
        run.pop(k, None)
    run |= {"finished": time.time(), "error": error or run.get("error"), "note": note or run.get("note")}
    st["runs"] = ([run] + (st.get("runs") or []))[:KEEP_RUNS]
    _write("state.json", st, market)


def _scans_done(cyc: dict[str, Any], market: str = "crypto") -> bool:
    """Run this check's own new scans, one at a time. True once every kind has finished or failed."""
    venue = "all" if market == "crypto" else None
    for kind in cyc["kinds"]:
        job = cyc["jobs"].setdefault(kind, {})
        if job.get("done"):
            continue
        if not job.get("id"):
            last = scan.latest(market, kind, venue)
            # scan.start would join a scan of this kind that began before this check, so wait for that one too
            if (last and last["status"] in ("queued", "running")) or scan.other_running(market, kind):
                cyc["stage_note"] = f"Waiting for another {NAME[market]} scan to finish, then running a new one"
                return False
            job["id"] = scan.start(market, kind, "all")
        found = scan.get(job["id"])
        if found and found["status"] in ("queued", "running"):
            at = found.get("progress") or {}
            cyc["stage_note"] = f"{kind.capitalize()} scan: {at.get('stage') or 'starting'}" + (
                f", {at['done']} of {at['total']}" if at.get("total") else "")
            return False
        job["done"] = True
        if not found or found["status"] != "done":
            job["error"] = f"{kind.capitalize()} scan failed: {(found or {}).get('error') or 'its result is missing'}"
    return True


def _count_call(st: dict[str, Any], now: float, cost: float | None = None) -> None:
    day = datetime.fromtimestamp(now, KL).date().isoformat()
    ai = st.get("ai") or {}
    if ai.get("day") != day:
        ai = {"day": day, "calls": 0, "cost": 0.0}
    st["ai"] = ai | ({"calls": ai["calls"] + 1} if cost is None else {"cost": ai["cost"] + cost})


def _pick_and_place(st: dict[str, Any], now: float, ask: Callable[..., dict[str, Any]], market: str = "crypto") -> None:
    cyc, cfg = st["cycle"], config_for(market)
    jobs = [j for v in cyc["jobs"].values() if not v.get("error") and (j := scan.get(v["id"])) and j.get("result")]
    errors = [v["error"] for v in cyc["jobs"].values() if v.get("error")]
    cyc["error"] = "; ".join(errors) or (None if jobs else "The scan results are missing.")
    failed_scans = {k: {"kind": k, "error": v["error"]} for k, v in cyc["jobs"].items() if v.get("error")}
    cyc["scans"] = list(failed_scans.values())
    if not jobs:
        return _finish(st, market=market)
    cyc["cancelled"] = _cancel_dropped(jobs, market)  # first, so a coin it frees can be offered again on this check
    read = None  # the crypto brief's verdicts; IDX has no such record
    if market == "crypto":
        try:
            read = market_read()
        except Exception:  # there are simply no verdicts to record
            log.exception("crypto brief not read")
    ledger = broker.load(LEDGER)
    held = {asset(x["symbol"]) for x in ledger["positions"] + ledger["orders"]}
    judged = list(st.get("judged") or [])
    cyc["found"], cands = candidates(jobs, set(judged), held, cfg)
    plans = limit_offers(jobs, set(judged), held | {asset(c["row"]["symbol"]) for c in cands}, cfg)
    reports = failed_scans | {r["kind"]: r for r in scan_report(jobs, set(judged), held, cfg, cands, plans)}
    cyc["scans"] = [reports[k] for k in cyc["kinds"] if k in reports]
    cands += plans
    flat = [c for c in cands if c["order"] != "near_miss" and (c["row"].get("spec") in FLAT or route(c["row"].get("spec")))]
    cands = [c for c in cands if c not in flat]
    cyc |= {"candidates": len(cands), "market": read}
    if flat:
        _place_flat(st, flat, judged, market)
        judged = list(st["judged"])
    if not cands:
        return _finish(st, note=why_none(jobs, market) + (
            " There was no new limit plan either: the best ones on this candle were already offered, or their coins are taken."
            if any(r.get("plans") and limit_offer(cfg, r["kind"]) for r in cyc["scans"]) else ""), market=market)
    limit = max_picks(len(cands), cfg)
    cyc |= {"stage": "picking", "stage_note": f"The agent is choosing from {len(cands)} candidates"}
    model, prompt = picker(market)
    _count_call(st, now)
    _write("state.json", st, market)
    try:
        out = ask(question(cands, ledger, limit, market, bool(cfg.get("take_all"))), prompt, model=model)
    except Exception as e:  # noqa: BLE001 - no answer: nothing is placed, and the same setups are offered next time
        return _finish(st, error=f"The agent did not answer, so nothing was placed: {str(e)[:200] or type(e).__name__}",
                       market=market)
    _count_call(st, now, float(out.get("cost_usd") or 0))
    try:
        picks, cyc["note"] = parse(out["text"], cands, limit, cfg)
    except ValueError:
        return _finish(st, error="The agent's answer could not be read, so nothing was placed.", market=market)
    if not settings(market)["running"]:
        return _finish(st, error="Paused before any order was placed.", market=market)
    st["judged"] = (judged + [c["key"] for c in cands])[-KEEP_JUDGED:]
    cyc |= {"stage": "placing", "stage_note": f"Placing {len(picks)} paper orders"}
    _write("state.json", st, market)
    for p in picks:
        p["risk_pct"] = risk_for(p["size"], cfg, p["row"].get("spec"))
        if not settings(market)["running"]:
            why: str | None = "Paused before this order."
        else:
            try:
                why = _order(p, cyc, cfg)
            except Exception as e:  # noqa: BLE001 - one coin without a price or a plan never stops the rest
                why = str(e)[:200] or type(e).__name__
        cyc["picks"].append(_shown(p, why))
        _write("state.json", st, market)
    _finish(st, market=market)


def _place_flat(st: dict[str, Any], flat: list[dict[str, Any]], judged: list[str], market: str) -> None:
    """Every signal of a FLAT or paper-route strategy, at its fixed risk, without asking the agent. Pause stops the
    rest; a paper-route strategy whose kill rule has fired is shown and skipped (D-188)."""
    cyc, cfg = st["cycle"], config_for(market)
    st["judged"] = (judged + [c["key"] for c in flat])[-KEEP_JUDGED:]
    for c in flat:
        spec = c["row"]["spec"]
        since = None if spec in FLAT else route(spec)
        rec = route_record(spec, since, broker.load(LEDGER)) if since else None
        risk = min(FLAT[spec] if rec is None else rec["risk_pct"], cap())
        p = {**c, "confidence": "flat", "confluence": sum(x["ok"] for x in c["points"]), "size": "flat",
             "risk_pct": risk, "against": str(c["row"].get("against") or "")[:200],
             "why": f"Taken on every signal at {risk:g}%, outside the picker, so the forward test measures the rule "
                    "as it was tested " + ("(D-177)." if rec is None else
                    f"(paper route since {since}, unpassed: {rec['trades']} closed trades, {rec['total_r']:+g}R, D-188).")}
        if rec and rec["state"] == "killed":
            why: str | None = (f"Not taken: its paper route is stopped ({rec['trades']} closed trades, "
                               f"{rec['total_r']:+g}R, mean {rec['mean_r']:+g}R; config/risk.yaml paper_route).")
        elif not settings(market)["running"]:
            why = "Paused before this order."
        else:
            try:
                why = _order(p, cyc, cfg)
            except Exception as e:  # noqa: BLE001 - one coin without a price or a plan never stops the rest
                why = str(e)[:200] or type(e).__name__
        cyc["picks"].append(_shown(p, why))
        _write("state.json", st, market)


def lid_closed() -> bool:
    """The lid is shut and the Mac is not fully awake. macOS then dark-wakes for a few seconds every 15-18 minutes, and a
    check started in one froze mid-scan (2026-12-06, D-172). A shut Mac that something keeps fully awake runs its checks
    (Rassam, 2026-12-22, D-217): only a full wake has the graphics capability. False when it cannot be read (not a Mac)."""
    try:
        out = subprocess.run(["ioreg", "-r", "-k", "AppleClamshellState", "-d", "1"], capture_output=True, text=True,
                             timeout=5, check=False).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    caps = re.search(r'"System Capabilities" = (\d+)', out)
    return '"AppleClamshellState" = Yes' in out and not (caps and int(caps[1]) & 2)  # 2 = graphics


def tick(now: float | None = None, ask: Callable[..., dict[str, Any]] | None = None, market: str = "crypto") -> None:
    """Move the market's bot along by one step. `ask` defaults to one small Claude call (tests pass a fake)."""
    now = time.time() if now is None else now
    with _lock(market) as got:
        if not got:  # the other process has it
            return
        s, st = settings(market), _read("state.json", {}, market)
        cyc = st.get("cycle")
        if cyc and cyc["stage"] != "scanning":  # we hold the lock, so whatever was working on it has stopped
            return _finish(st, error="The app stopped during this check. Orders already placed stay; the rest were not placed.",
                           market=market)
        if not s["running"]:
            if cyc:
                _finish(st, error=f"Paused before any {'stock' if market == 'idx' else 'coin'} was picked.", market=market)
            return
        if not cyc:
            due = now >= due_at(s, st, market) or (
                market == "crypto" and notice_due(float(st.get("last") or 0), now))
            if not due or lid_closed():  # a due check starts once the Mac is fully awake
                return
            cyc = {"id": uuid.uuid4().hex[:10], "started": now, "finished": None, "kinds": s["kinds"], "found": 0,
                   "candidates": 0, "market": None, "note": None, "error": None, "picks": [], "cancelled": [],
                   "stage": "scanning", "stage_note": "Starting the scan", "jobs": {}}
            st |= {"cycle": cyc, "last": now}
        try:
            if not _scans_done(cyc, market):
                return _write("state.json", st, market)
            if ask is None:
                from lemma.core.claude_cli import ask
            _pick_and_place(st, now, ask, market)
        except Exception as e:  # close the check with its reason: a retry every 15 seconds could repeat the AI call
            log.exception("forward bot check failed")
            if "cycle" in st:
                _finish(st, error=f"The check failed: {type(e).__name__}: {str(e)[:200]}", market=market)


# ── for the Screener panel and the chart's Paper panel ───────
def status(market: str = "crypto") -> dict[str, Any]:
    """Play or pause, the current step, the market bot's open trades and its latest checks."""
    from lemma.forwardtest import (  # here, not at the top: they import this module
        books,
        flow_book,
        lit_nq,
        options,
        trend_book,
    )

    s, st, cfg = settings(market), _read("state.json", {}, market), config_for(market)
    cyc = st.get("cycle")
    ledger = broker.load(LEDGER)
    mine = lambda xs: [x for x in xs if (x.get("setup") or {}).get("bot") and x["market"] == market]
    pos, orders = mine(ledger["positions"]), mine(ledger["orders"])
    equity = broker.account(ledger, market)
    total = sum(x["risk"] for x in pos) + sum(x["sized"]["loss_at_stop"] for x in orders)
    today = datetime.now(KL).date().isoformat()
    ai = st.get("ai") if (st.get("ai") or {}).get("day") == today else None
    hours = 24 if market == "crypto" else IDX_HOURS[1] - IDX_HOURS[0]  # IDX: weekdays only
    return {
        "market": market, "running": s["running"], "every_min": s["every_min"], "kinds": s["kinds"],
        "stage": "paused" if not s["running"] else cyc["stage"] if cyc else "waiting",
        "stage_note": cyc["stage_note"] if cyc and s["running"] else None,
        "next_at": due_at(s, st, market) if s["running"] and not cyc else None,
        "ai": {"model": picker(market)[0], "calls_per_day": hours * 60 // s["every_min"],
               "calls_today": ai["calls"] if ai else 0, "cost_today_usd": round(ai["cost"], 4) if ai else None},
        "sizes": {k: risk_for(k, cfg) for k in LEVELS} | {"cap": cap()},
        "early": {"on": s["early"], "closed": sum(1 for t in mine(ledger["trades"]) if t["reason"] == "early"),
                  "rules": [{"id": r, "label": early.LABELS.get(r, r), "groups": g,
                             "on": (s.get("early_rules") or {}).get(r, True)} for r, g in early_rules_of(market).items()]},
        "open": {"positions": len(pos), "orders": len(orders),
                 "risk_pct": round(100 * total / (equity["start"] + equity["realized"]), 2)},
        "runs": st.get("runs") or [],
        "options": past_broken(options.status) if market == "crypto" else None,  # V36 condor on paper, D-188
        "lit_nq": past_broken(lit_nq.status) if market == "crypto" else None,  # LIT NQ on paper, D-198 (runs under crypto Play)
        "flow_book": past_broken(flow_book.status) if market == "crypto" else None,  # hedged long/short book, round 17
        "trend_book": past_broken(trend_book.status) if market == "crypto" else None,  # trend on major coins, unpassed, D-217
        "books": books.live(market)}  # the survivors of round 19 (D-220) and later; crypto also lists the US books


def _loop() -> None:
    from lemma.forwardtest import (  # here, not at the top: they import this module
        flow_book,
        lit_nq,
        options,
        trend_book,
    )

    while True:
        for market in MARKETS:
            try:
                tick(market=market)
            except Exception:  # one bad look must not end the bot, nor stop the other market's
                log.exception("forward bot tick failed (%s)", market)
        try:
            options.tick()  # V36 on paper (D-188): it checks Play and the lid itself, and never raises on a failed call
        except Exception:
            log.exception("options paper job failed")
        try:
            lit_nq.tick()  # LIT NQ on paper (D-198): the same guards, one LSE read at most per call
        except Exception:
            log.exception("LIT NQ paper job failed")
        try:
            flow_book.tick()  # crypto flow book on paper (round 17): the same guards, one rebalance a UTC day
        except Exception:
            log.exception("flow book paper job failed")
        try:
            trend_book.tick()  # trend on major coins on paper, unpassed (D-217): the same guards and money code
        except Exception:
            log.exception("trend book paper job failed")
        time.sleep(TICK)


def start() -> None:
    global _started
    if _started or os.environ.get("LEMMA_NO_SCHEDULER"):
        return
    _started = True
    threading.Thread(target=_loop, name="forward-bot", daemon=True).start()
    from lemma.forwardtest import books  # here, not at the top: the books import this module

    books.start()
