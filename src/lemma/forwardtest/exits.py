"""A strategy's own exits on a paper trade, so a forward test runs the strategy that was backtested (D-128).

Before this, a paper trade had only its stop, its target and the Close button. Exit rules, time stops, partial
take-profits, break-even, SL+ and trailing stops never ran, and a strategy with no target was sold at 2R.

Two clocks, as in backtest/engine.py:
- The broker's own bars (1 minute at first) fill the stop, the target and partial take-profits.
- Everything else is decided when one of the STRATEGY's bars closes and acts from the next broker bar: the exit rule,
  early take-profit and time stops close at its open; break-even, SL+ and the trailing stop move the stop, using the best
  price up to then. Moving a stop on 1-minute bars would stop trades out on noise the backtest never sees.

The signals come from build_signals, and the time stops include the batch tests' holding limits (batch.stock_spec), so a
rule cannot mean one thing in a backtest and another here. A trade keeps the file it was opened with (a copy named by
its content, next to the ledger), so editing or deleting a strategy never changes an open trade.
"""

from __future__ import annotations

import dataclasses
import hashlib
import math
import os
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.backtest import batch
from lemma.core.registry import ROOT
from lemma.data.market import load_ohlcv
from lemma.screener import scan
from lemma.strategies import expr
from lemma.strategies.spec import StrategySpec, build_signals, load_spec, trade_kind
from lemma.ta.indicators import atr as atr_fn

# Yahoo's IDX bars run about 10 minutes behind (ui/src/api.ts, live_at), so a stock bar is trusted only this many
# seconds after it closed, twice that. The trade waits for it, so this delays an exit, never skips it.
LATE = 1_200
# The holding limits (cap_days, soft_days) of trades opened before 2026-12-25, whose ledger entry does not carry its own.
OLD_LIMITS = {"swing": (126, 105), "intraday": (15, 5), "bagger": (None, None)}
_kept = threading.local()


@contextmanager
def reads_once() -> Iterator[None]:
    """Inside it, `read` asks for the same bars one time on this thread: broker.snapshot reads them before it takes the
    ledger's lock and decides on them under it. A failed read is kept too, so a dead feed is not waited for twice."""
    _kept.bars = {}
    try:
        yield
    finally:
        _kept.bars = None


def read(load: Callable[..., pd.DataFrame], symbol: str, tf: str, start: str) -> pd.DataFrame:
    kept = getattr(_kept, "bars", None)
    if kept is None:
        return load(symbol, tf, start)
    key = (symbol, tf, start)
    if key not in kept:
        try:
            kept[key] = load(symbol, tf, start)
        except Exception as e:  # noqa: BLE001 - raised below, as often as it is asked for
            kept[key] = e
    if isinstance(kept[key], Exception):
        raise kept[key]
    return kept[key]


def _dir(ledger: Path) -> Path:
    return ledger.parent / "paper-specs"


def freeze(spec_path: str, tf: str, ledger: Path) -> dict[str, Any] | None:
    """What a new trade keeps of its strategy: a copy of its file, the bar size its setup fired on (`tf`), its partials
    and its stop moves. `until` is the close of the last of its bars that was read, `known` is how far its exits have been decided, `todo` what those bars decided but
    has not been acted on yet, `done` how many partials were taken and `limits` the batch tests' holding limits in trading
    days when it was opened, so a later change of batch.MODES never moves an open trade's exit. None for an all-coins
    plan, which has no strategy. Raises when the file is gone or cannot be read: without its strategy's exits the trade
    would not test it."""
    src = ROOT / spec_path
    if src.suffix != ".yaml":
        return None
    if tf not in scan.TF_SECONDS:
        raise ValueError(f"Paper trades can't run exits on {tf or 'unknown'} candles.")
    if not src.is_file():  # scans are kept for two days, so a deleted strategy's setups can still be on screen
        raise ValueError("Its strategy was deleted, so this setup can't be opened.")
    text = src.read_text(encoding="utf-8")
    spec = load_spec(src)
    name = f"{hashlib.sha256(text.encode()).hexdigest()[:16]}.yaml"
    out = _dir(ledger) / name
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, out)
    man = spec.exit.get("manage") or {}
    be = man.get("breakeven_at_r")
    trail = man.get("trail") or {}
    mode = batch.MODES[trade_kind(spec.raw, spec.timeframe)]
    return {"file": name, "tf": tf, "limits": [mode["cap_days"], mode["soft_days"]],
            "partials": sorted(([float(x["at_r"]), float(x["pct"])] for x in man.get("partials") or []), key=lambda x: x[0]),
            "breakeven_at_r": None if be is None else float(be),
            "lock": [[float(x["at_r"]), float(x["to_r"])] for x in man.get("lock") or []],
            "trail": [float(trail["mult"]), float(trail.get("after_r", 0) or 0)] if trail.get("mult") else None,
            "done": 0, "until": None, "known": None, "todo": []}


def _bars(p: dict[str, Any], now: float) -> pd.DataFrame:
    """The strategy's closed bars, with about as many before the trade as the live scan reads."""
    tf, crypto = p["exits"]["tf"], p["market"] == "crypto"
    step = scan.TF_SECONDS[tf]
    days = scan.BARS * step / 86_400 if crypto else 1_000 if tf == "1d" else 120
    start = datetime.fromtimestamp(p["opened"], UTC) - timedelta(days=days)
    df = read(load_ohlcv, p["symbol"], tf, start.strftime("%Y-%m-%d"))
    at = pd.Timestamp(now, unit="s", tz="UTC")
    df = df[df.index + pd.Timedelta(seconds=step) <= at]
    df.attrs["symbol"] = p["symbol"]
    return df


def _as_tested(spec: StrategySpec, p: dict[str, Any], df: pd.DataFrame) -> StrategySpec:
    """The strategy with the batch tests' holding limits, as in the version its grade comes from. Only the limits are
    copied: the batch also drops a stock strategy's short side, which would leave a short without its exit rule."""
    if p["market"] not in batch.MARKETS:  # no batch tests forex or commodities: its own limits only
        return spec
    mode = trade_kind(spec.raw, spec.timeframe)
    limits = p["exits"].get("limits") or OLD_LIMITS[mode]
    per_day = 1 if p["exits"]["tf"] == "1d" else batch.bars_per_day(df, batch.MARKETS[p["market"]]["tz"])
    cap, soft = (int(days) * per_day if days else None for days in limits)
    tested = batch.stock_spec(spec, mode, p["symbol"], cap, None, soft).exit
    return dataclasses.replace(spec, exit=spec.exit | {k: tested[k] for k in ("time_stop_bars", "soft_time_stop_bars")})


def _clock(p: dict[str, Any]) -> tuple[int, int]:
    """(seconds between the times one of its strategy's bars can close, how late its data can be). Crypto bars close on
    the clock. Stock sessions start on the hour or the half hour, so their intraday bars close on one of those."""
    step = scan.TF_SECONDS[p["exits"]["tf"]]
    if p["market"] == "crypto":
        return step, 0
    return (step if step >= 86_400 else min(step, 1_800)), LATE


def due(p: dict[str, Any]) -> float:
    """How far its exits are decided: up to the next time one of its strategy's bars can close. A trade is never walked
    past this, so a late or failed read can delay an exit, but not skip it or use prices from after the bar closed."""
    known = p["exits"].get("known")
    grid, _ = _clock(p)
    return known if known is not None else (p["opened"] // grid + 1) * grid


def _decide(p: dict[str, Any], df: pd.DataFrame, first: int, new: list[int], ledger: Path) -> list[dict[str, Any]]:
    """What each of the bars `new` decided at its close, up to the first close of the trade. `first`: the bar it opened in."""
    x, long = p["exits"], p["side"] == "long"
    if first == 0:
        raise ValueError(f"The {x['tf']} bars do not go back to before the trade opened.")
    # shortcut: xrank()'s peer bars stay cached for 10 minutes. No exit rule uses xrank; clear those too if one does.
    expr._BTC_MEMO.clear()  # also kept for 10 minutes, so it may end before the bar that just closed
    spec = _as_tested(load_spec(_dir(ledger) / x["file"]), p, df)
    sig = build_signals(spec, df)
    d, close = (1 if long else -1), df["close"].to_numpy(float)
    rule = np.asarray(sig["exit_long" if long else "exit_short"], bool)
    early = np.asarray(sig["early_long" if long else "early_short"], bool)
    man = spec.exit.get("manage") or {}
    min_r = float((man.get("take_early") or {}).get("min_r", 0.5))
    atr = atr_fn(df, int((man.get("trail") or {}).get("length", 14))).to_numpy(float) if x["trail"] else None
    hard, soft = spec.exit.get("time_stop_bars"), spec.exit.get("soft_time_stop_bars")
    out: list[dict[str, Any]] = []
    for i in new:
        held, gain = i - first + 1, d * (close[i] - p["entry"])
        why = ("exit_rule" if rule[i] else "early_profit" if early[i] and gain >= min_r * p["dist"] else
               "time_stop" if hard and held >= int(hard) else
               "soft_time_stop" if soft and held >= int(soft) and gain > 0 else None)
        a = float(atr[i]) if atr is not None else math.nan
        out.append({"t": df.index[i].timestamp() + scan.TF_SECONDS[x["tf"]], "close": why, "atr": a if math.isfinite(a) else None})
        if why:
            break
    return out


def check(p: dict[str, Any], now: float, ledger: Path) -> float:
    """Read the strategy bars that closed since the last check and add what each one decided to `todo`, oldest first.
    Returns how far the trade may be walked.

    An entry is {t, close, atr}: when the bar closed (it acts from then), why to close the trade or None, and the ATR for
    a trailing stop. The first close ends the list. It is kept in the ledger until the walk acts on it. Raises when the
    bars cannot be read or decided, and then nothing is marked as read: the caller walks the trade only as far as `due`,
    so its stop and target still work up to there, and the next read tries again."""
    x, crypto = p["exits"], p["market"] == "crypto"
    if x["todo"] and x["todo"][-1]["close"]:
        return math.inf
    step, (grid, late) = scan.TF_SECONDS[x["tf"]], _clock(p)
    if now < due(p) + late:  # none of its bars can have closed since the last read
        return due(p)
    df = _bars(p, now - late)
    opens = df.index.as_unit("ns").asi8 / 1e9
    # the strategy bar the trade opened in; between two sessions, the next one
    first = int(np.searchsorted(opens + step, p["opened"], side="right"))
    seen = x["until"] if x["until"] is not None else p["opened"]
    new = [i for i in range(first, len(df)) if opens[i] + step > seen]
    decided = _decide(p, df, first, new, ledger) if new else []
    # from here nothing can fail, so a bar is never marked as read without its decision
    x["todo"] += decided
    if decided:
        x["until"] = decided[-1]["t"]
        if decided[-1]["close"]:
            return math.inf
    # A crypto bar that should be there and is not is late, so the trade waits. A stock may simply not be trading then.
    # shortcut: a stock bar over LATE late would be taken for a closed market; check the exchange calendar if one ever is.
    if not crypto:
        x["known"] = ((now - late) // grid + 1) * grid
    elif decided:
        x["known"] = x["until"] + step
    return due(p)


def move_stop(p: dict[str, Any], atr: float | None, breakeven: float) -> None:
    """Break-even, SL+ and the trailing stop, from the best price so far. The stop only ever moves towards profit.
    `breakeven`: the entry plus the costs of both sides."""
    x, d, r = p["exits"], (1 if p["side"] == "long" else -1), p["dist"]
    best = p["high"] if d == 1 else p["low"]
    reached = d * (best - p["entry"]) / r
    levels = [p["entry"] + d * to * r for at, to in x["lock"] if reached >= at]
    if x["breakeven_at_r"] is not None and reached >= x["breakeven_at_r"]:
        levels.append(breakeven)
    if x["trail"] and atr is not None and reached >= x["trail"][1]:
        levels.append(best - d * x["trail"][0] * atr)
    for level in levels:
        p["stop"] = max(p["stop"], level) if d == 1 else min(p["stop"], level)
