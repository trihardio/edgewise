"""Stocks batch: one strategy tested on many IDX or NASDAQ stocks, as a swing or an intraday setup.

Holding rules per mode (Rassam, 2026-11-25):
- `swing`: daily bars, held for months, no time cap (only the strategy's own `time_stop_bars`, if it has one).
- `intraday`: hourly bars, held at most 15 trading days (3 weeks); from 5 trading days (a week, "aim to close after
  7 days") it leaves at the next open on the first close in profit (`soft_time_stop_bars`).
- `bagger`: daily bars, no time cap, for stocks that may multiply; a placeholder until Rassam designs it.
A cap is min(own, cap) on a COPY of the spec, the YAML is never touched. The market comes from the symbols (IDX:… or
NASDAQ:…; one market per batch) and sets the costs from `config/markets.yaml` (IDX: lot 100, buy 0.15% / sell 0.25%,
10 bps; US: lot 1, 2 bps), the account (IDR 100M or USD 10k) and the exchange clock. Long only in both: IDX retail
cannot short, and US borrow fees and locates are not modelled.

A job runs in a background thread, at most 4 stocks at once for every job together (Yahoo). Finished jobs are saved to
`data/results/batch/<job_id>.json`; a job still running when the server reloads is lost. Each stock's full result is
saved like a normal backtest (`batch.<job_id>.<slug>__IDX-XXXX__<tf>`, read by GET /api/backtests/{id}) but stays out
of the Saved tests list and the strategy grades (see service._file).
"""

from __future__ import annotations

import copy
import dataclasses
import json
import math
import os
import random
import re
import statistics
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import suppress
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.backtest import engine, metrics, pumps, report, service
from edgewise.backtest.grade import rules_key
from edgewise.core.jsonsafe import sanitize
from edgewise.data import binance_budget, breadth, heatmap
from edgewise.data.market import SourceDown, load_ohlcv
from edgewise.strategies.spec import StrategySpec, load_spec

ROOT = Path(__file__).resolve().parents[3]
BATCH_DIR = ROOT / "data" / "results" / "batch"
TRADES_DIR = BATCH_DIR / "trades"  # one file per job: the pooled OOS trades and the IS R values (kept out of the job file)
# min_gain_pct: the smallest net gain per trade Rassam counts as worth a swing (10-15%) or an intraday trade (3-5%),
# set 2026-11-25. Rows and the summary report how many trades reach it; it does not change any strategy's exits.
# cap_days / soft_days: trading days (None = no cap); 5 trading days is the 7 calendar days Rassam aims for.
# Swing: at most 6 months (126 trading days), and from 5 months (105) out on the first close in profit (2026-11-25).
MODES = {"swing": {"tf": "1d", "cap_days": 126, "soft_days": 105, "start": "2018-01-01", "min_gain_pct": 10.0},
         "intraday": {"tf": "1h", "cap_days": 15, "soft_days": 5, "start": None, "min_gain_pct": 3.0},
         # bagger: set up 2026-11-25, rules to come; "worth it" is a doubling
         "bagger": {"tf": "1d", "cap_days": None, "soft_days": None, "start": "2018-01-01", "min_gain_pct": 100.0}}
INTRADAY_DAYS = 720          # Yahoo keeps about 730 days of 1h bars; stay inside it
MAX_SYMBOLS, MAX_WORKERS = 60, 4
# Each job runs in its own process (DETACH): the dev API runs `uvicorn --reload --reload-dir src`, so any saved .py
# file (another tab's edit) restarted the server and killed in-thread jobs silently mid-run (2026-11-25, stuck at 44/838).
# The worker saves its progress every PROGRESS_SECONDS. Tests run in a thread (DETACH False). Two jobs at once means
# two pools of MAX_WORKERS Yahoo requests.
DETACH, PROGRESS_SECONDS, STARTUP_SECONDS = True, 2.0, 120
MIN_BARS = 200               # fewer bars cannot hold warm-up plus a 70/30 split
ORDERS = 50                  # demo account: seeded orders of same-time entries, the median run is shown (round 14.5)
RANK_MIN_TRADES = 3          # best/worst lists skip stocks with fewer OOS trades: one lucky trade is not a ranking
# Per market: the default universe file, the symbol form, the exchange clock and the account. `close` is the local time
# after which today's daily bar counts as closed (IDX post-closing ends 16:15 Jakarta; US closes 16:00, +30 min margin).
MARKETS: dict[str, dict[str, Any]] = {
    "idx": {"prefix": "IDX", "universe": "lq45", "label": "LQ45", "symbol": re.compile(r"IDX:[A-Z0-9]{2,6}"),
            "tz": "Asia/Jakarta", "close": (16, 15), "currency": "IDR",
            "equity": 100_000_000},  # the specs' 10,000 is a dollar figure: it cannot buy one 100-share lot
    "us": {"prefix": "NASDAQ", "universe": "ndx100", "label": "Nasdaq-100", "symbol": re.compile(r"NASDAQ:[A-Z]{1,5}"),
           "tz": "America/New_York", "close": (16, 30), "currency": "USD", "equity": 10_000},
    # crypto (2026-11-28): Binance spot pairs, long AND short, 24/7 bars in UTC, a $10k account. The bar size is the
    # strategy's own timeframe (crypto strategies run 15m to 1d). Costs: spot taker fee (perp fee for .P), slippage tier and
    # perpetual funding (config/markets.yaml crypto, engine.Costs.funding_pct_8h).
    "crypto": {"prefix": "BINANCE", "universe": "binance_top", "label": "Binance top 40",
               # Binance spot pairs, and every Binance and Bybit USDT perpetual (`.P`, D-096): funding is charged
               "symbol": re.compile(r"(BINANCE|BYBIT):[A-Z0-9]{2,20}USDT(\.P)?"), "tz": "UTC", "close": (0, 0), "currency": "USDT",
               "equity": 10_000},
}
CRYPTO_TOP = 40                                   # coins in the binance_top universe (data/crypto_universe.py)
# name -> (market, label). idx_all is every Jakarta-listed stock Yahoo's screener lists (about 840; the IDX Brief's
# cached list, refreshed weekly), illiquid names included; each row carries its traded value so they can be told apart.
UNIVERSES = {"lq45": ("idx", "LQ45"), "idx_all": ("idx", "All IDX"), "ndx100": ("us", "Nasdaq-100"),
             "binance_top": ("crypto", "Binance top 40"),
             # every live coin perpetual on the venue, most traded first (data/crypto_universe.perps), about 500 each
             "binance_all": ("crypto", "All Binance perps"), "bybit_all": ("crypto", "All Bybit perps")}
LIQUID_VALUE = {"idx": float(yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8"))
                             ["hunter"]["liquidity"]["idx_min_value"])}  # Rp 5 bn a day
IDX_EQUITY = MARKETS["idx"]["equity"]
JOB_ID_RE = re.compile(r"[0-9a-f]{12}")
ROW_KEYS = ("symbol", "name", "bars", "period", "trades", "trades_is", "win_rate_pct", "profit_factor",
            "expectancy_r", "expectancy_r_is", "return_pct", "max_drawdown_pct", "gates_passed", "gates_total",
            "verdict", "time_stop_bars", "result_id", "error", "value_traded", "avg_trade_pct", "avg_win_pct",
            "hit_min_pct")

_JOBS: dict[str, dict[str, Any]] = {}
_LOCK = threading.Lock()
_SLOTS = threading.BoundedSemaphore(MAX_WORKERS)  # shared by all jobs: Yahoo sees at most 4 requests at once


class BatchInputError(ValueError):
    """The request is wrong (the route answers 400)."""


# ── inputs ───────────────────────────────────────────────────
def market_of(symbol: str) -> str:
    if symbol.startswith(("BINANCE:", "BYBIT:")):
        return "crypto"
    return "us" if symbol.startswith("NASDAQ:") else "idx"


def crypto_tier(symbol: str) -> str:
    """The slippage tier: BTC and ETH are majors on any venue, spot or perp; every other coin is an alt."""
    return "majors" if re.sub(r"USDT(\.P)?$", "", symbol.partition(":")[2]) in {"BTC", "ETH"} else "alts"


def universe_rows(name: str = "lq45") -> list[tuple[str, str]]:
    if name == "binance_top":  # today's most traded Binance coins that also have a coin perpetual, cached a week
        from edgewise.data import crypto_universe
        return [(r["symbol"], r["base"]) for r in crypto_universe.top(CRYPTO_TOP)]
    if name in ("binance_all", "bybit_all"):
        from edgewise.data import crypto_universe
        return [(r["symbol"], r["base"]) for r in crypto_universe.perps(name.split("_")[0])]
    if name == "idx_all":
        from edgewise.brief.data import universe  # Yahoo screener, exchange JKT, cached a week
        return [(f"IDX:{u['ticker'].upper()}", (u.get("name") or "").strip()) for u in universe()
                if MARKETS["idx"]["symbol"].fullmatch(f"IDX:{u['ticker'].upper()}")]
    prefix = MARKETS[UNIVERSES[name][0]]["prefix"]
    return [(f"{prefix}:{r['symbol'].strip().upper()}", (r.get("name") or "").strip())
            for r in heatmap.load_universe(name)[0] if r.get("symbol")]


def resolve_universe(universe: str | None, symbols: list[str] | None) -> tuple[list[tuple[str, str]], str]:
    """(symbol, name) pairs and a label. An explicit `symbols` list wins over `universe`."""
    if symbols is not None:
        out: list[str] = []
        for raw in symbols:
            s = str(raw).strip().upper()
            if not any(m["symbol"].fullmatch(s) for m in MARKETS.values()):
                raise BatchInputError(f"'{str(raw)[:40]}' is not an IDX, NASDAQ, Binance or Bybit symbol. "
                                      "Write it like IDX:BBRI, NASDAQ:AAPL, BINANCE:SOLUSDT or BYBIT:SOLUSDT.P.")
            if s not in out:
                out.append(s)
        if not out:
            raise BatchInputError("symbols is empty. List at least one symbol or use a universe (lq45, idx_all, "
                                  "ndx100).")
        markets = {market_of(s) for s in out}
        if len(markets) > 1:
            raise BatchInputError("The list mixes IDX and NASDAQ stocks. One batch runs one market's costs: "
                                  "split the list.")
        if len(out) > MAX_SYMBOLS:
            raise BatchInputError(f"{len(out)} symbols is too many: the limit is {MAX_SYMBOLS} per batch.")
        known = dict(universe_rows(MARKETS[markets.pop()]["universe"]))
        return [(s, known.get(s, "")) for s in out], "custom"
    name = (universe or "lq45").lower()
    if name not in UNIVERSES:
        raise BatchInputError(f"Unknown universe '{str(universe)[:40]}'. Use 'lq45' or 'idx_all' (IDX), 'ndx100' "
                              "(NASDAQ), 'binance_top', 'binance_all' or 'bybit_all' (crypto), or pass symbols.")
    return universe_rows(name), UNIVERSES[name][1]


def effective_start(mode: str, start: str | None, today: date | None = None) -> str:
    """The request's start, else the mode's default. The spec's own `start` is not used: it was written for the
    strategy's first market (often crypto). Hourly bars are clamped to what Yahoo still serves."""
    if MODES[mode]["tf"] == "1d":
        return start or str(MODES[mode]["start"])
    floor = ((today or date.today()) - timedelta(days=INTRADAY_DAYS)).isoformat()
    return max(start or floor, floor)  # ISO dates sort as text


# ── one stock ────────────────────────────────────────────────
def bar_tf(spec: StrategySpec, mode: str, symbol: str) -> str:
    """The bar size a symbol runs on: the mode's for stocks, the strategy's own for crypto (15m to 1d)."""
    return str(spec.timeframe) if market_of(symbol) == "crypto" and spec.timeframe else str(MODES[mode]["tf"])


def stock_spec(spec: StrategySpec, mode: str, symbol: str, cap_bars: int | None, rules: list[str] | None = None,
               soft_bars: int | None = None) -> StrategySpec:
    """A copy of `spec` for one stock: its market's costs and account, the mode's bar size, long only, time stop
    capped (None = the strategy's own, if any), the soft time stop set, and the batch filter's `rules` added to the
    long entry rules (see pumps.filter_rules)."""
    def bars(k: str) -> int:
        try:
            return int(float(spec.exit.get(k) or 0))
        except (TypeError, ValueError):
            return 0
    own = bars("time_stop_bars")
    stop = (min(own, cap_bars) if own > 0 else cap_bars) if cap_bars else (own or None)
    own_soft = bars("soft_time_stop_bars")
    soft = (min(own_soft, soft_bars) if own_soft > 0 else soft_bars) if soft_bars else (own_soft or None)
    m = market_of(symbol)
    long = dataclasses.replace(spec.long, rules=[*spec.long.rules, *rules]) if rules and spec.long else spec.long
    return dataclasses.replace(
        spec, market=m, symbols=[symbol], timeframe=bar_tf(spec, mode, symbol), long=long,
        short=spec.short if m == "crypto" else None, costs="market",
        raw={**spec.raw, "crypto_tier": crypto_tier(symbol)} if m == "crypto" else spec.raw,
        exit={**spec.exit, "time_stop_bars": stop, "soft_time_stop_bars": soft}, risk={**spec.risk, "initial_equity": MARKETS[m]["equity"]})


def bars_per_day(df: pd.DataFrame, tz: str = "Asia/Jakarta") -> int:
    """Median bars per trading day in the exchange's time zone, measured from the data (1h bars: 7 on IDX, one is
    the closing auction; 7 on US regular hours, the last is 15:30-16:00)."""
    days = pd.Series(1, index=df.index.tz_convert(tz).date).groupby(level=0).sum()
    return max(1, round(float(days.median())))


def closed_bars(df: pd.DataFrame, tf: str, now: pd.Timestamp | None = None, market: str = "idx") -> pd.DataFrame:
    """Drop the last bar while it is still forming: signals may only use bars closed at decision time."""
    now = now if now is not None else pd.Timestamp.now(tz="UTC")
    last = df.index[-1]
    if tf != "1d":  # conservative: a bar counts as open until one bar length after its stamp
        forming = last + pd.Timedelta(tf.replace("m", "min") if tf.endswith("m") else tf) > now
    else:  # a daily bar is stamped 00:00 UTC on its trading date
        local = now.tz_convert(MARKETS[market]["tz"])
        forming = last.date() == local.date() and (local.hour, local.minute) < MARKETS[market]["close"]
    return df.iloc[:-1] if forming else df


def _num(x: Any, nd: int) -> float | None:
    return None if x is None or not math.isfinite(x) else round(float(x), nd)


def run_one(spec: StrategySpec, mode: str, symbol: str, name: str, start: str, oos: float,
            job_id: str, filter_: str = "none", skip: dict[str, dict[str, Any]] | None = None,
            end: str | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    """(row, pool). Never raises: a stock that cannot be tested gets an `error` row and the batch goes on.
    `pool` holds the out-of-sample R values and win count for the pooled summary. `end` (exclusive) fixes the window,
    so the bars are cached on disk and a rerun reads them instead of asking Yahoo again."""
    row: dict[str, Any] = dict.fromkeys(ROW_KEYS)
    row |= {"symbol": symbol, "name": name, "bars": 0, "trades": 0}
    pool: dict[str, Any] = {"r": [], "wins": 0, "pct": [], "trades": [], "is_r": [], "x2": (None, 0)}
    if skip and symbol in skip:  # the pump reviewer judged it manipulated: not tested at all
        why = skip[symbol]
        row["error"] = (f"skipped: the pump reviewer judged it a pump-and-dump ({why.get('reviewed') or 'date unknown'}): "
                        f"{why.get('reason') or 'no reason given'}")[:240]
        return row, pool
    try:
        tf, m = bar_tf(spec, mode, symbol), MARKETS[market_of(symbol)]
        with binance_budget.bulk():
            df = closed_bars(load_ohlcv(symbol, tf, start, end), tf, market=market_of(symbol))
        row["bars"] = len(df)
        per_day = 1 if tf == "1d" else bars_per_day(df, m["tz"])
        day_value = (df["close"] * df["volume"]).tail(60 * per_day).groupby(df.index[-60 * per_day:].date).sum()
        row["value_traded"] = _num(float(day_value.median()), 0) if len(day_value) else None  # median a day, last 60
        if len(df) < MIN_BARS:
            raise ValueError(f"only {len(df)} {tf} bars since {start} (need at least {MIN_BARS})")
        cap, soft = ((int(MODES[mode][k]) * per_day if MODES[mode][k] else None) for k in ("cap_days", "soft_days"))
        s = stock_spec(spec, mode, symbol, cap, pumps.filter_rules(market_of(symbol), per_day) if filter_ == "clean" else None,
                       soft)
        cut_at = metrics.common_cut(start, end, oos) if isinstance(oos, float) else oos  # one date for every stock
        out = service.run_backtest(s, symbol, df, cut_at, write_report=False)
        full = service.full_result(out)
        full["id"] = f"{service.BATCH_PREFIX}{job_id}.{full['id']}"
        full["batch"] = {"job_id": job_id, "mode": mode, "time_stop_bars": s.exit["time_stop_bars"],
                         "long_only": market_of(symbol) != "crypto", "initial_equity": m["equity"],
                         "currency": m["currency"]}
        service._save(full)
        is_, o = out["stats"]["is"], out["stats"]["oos"]
        g = out["gates"]
        row |= {"period": out["period"], "trades": o["trades"], "trades_is": is_["trades"],
                "win_rate_pct": _num(o.get("win_rate_pct"), 1), "profit_factor": _num(o.get("profit_factor"), 2),
                "expectancy_r": _num(o.get("expectancy_r"), 3), "expectancy_r_is": _num(is_.get("expectancy_r"), 3),
                "return_pct": _num(o.get("return_pct"), 2), "max_drawdown_pct": _num(o.get("max_drawdown_pct"), 1),
                "gates_passed": sum(x["pass"] for x in g.values()), "gates_total": len(g),
                "verdict": out["verdict"], "time_stop_bars": s.exit["time_stop_bars"], "result_id": full["id"]}
        t, cut = out["result"].trades, out["cut"]
        if not t.empty and cut is not None:
            is_r = [float(x) for x in t.loc[t["entry_time"] < cut, "r"]]
            t = t[t["entry_time"] >= cut]  # the same cut metrics.split_is_oos uses
            pct = trade_pct(t)
            x2 = out["stats"]["x2"]
            pool = {"r": [float(x) for x in t["r"]], "wins": int((t["pnl"] > 0).sum()), "pct": pct, "is_r": is_r,
                    "trades": trade_records(t, symbol, row["value_traded"]),
                    "x2": (x2.get("expectancy_r"), int(x2.get("trades") or 0)),
                    "x2_oos": (out["x2_oos"]["expectancy_r"], out["x2_oos"]["trades"])}
            row |= pct_stats(pct, float(MODES[mode]["min_gain_pct"]))
    except SourceDown:
        raise  # the source is down for every stock: _run_job stops the batch
    except Exception as e:  # noqa: BLE001 - providers and the engine raise many types; one stock must not stop the batch
        row["error"] = (str(e) or type(e).__name__)[:240]
    return row, pool


def trade_pct(t: pd.DataFrame) -> list[float]:
    """Each trade's net gain in % of the money put in (fees and slippage included): the move a swing trader counts,
    not the account return (1% risk per trade turns a +15% trade into about +2% of the account)."""
    cost = (t["entry"] * t["qty"]).abs()
    return [float(x) for x in (100 * t["pnl"] / cost.where(cost > 0)).dropna()]


def _px(v: float) -> float | None:
    """A price to 6 significant figures. Four decimals made coins under $0.00005 (PEPE, SHIB, BONK) entry = stop = 0,
    so the demo account dropped them or divided by zero, and mis-sized coins under about $0.01 (crypto round 2)."""
    return float(f"{v:.6g}") if np.isfinite(v) else None


def trade_records(t: pd.DataFrame, symbol: str, value_traded: float | None) -> list[dict[str, Any]]:
    """Out-of-sample trades for the pooled views: times as epoch seconds, net % on the money put in, R, MFE/MAE."""
    cost = (t["entry"] * t["qty"]).abs()
    out = []
    for (_, x), c in zip(t.iterrows(), cost, strict=True):
        if not c:
            continue
        out.append({"symbol": symbol, "entry_time": int(x["entry_time"].timestamp()),
                    "exit_time": int(x["exit_time"].timestamp()), "entry": _px(float(x["entry"])),
                    "exit": _px(float(x["exit"])), "stop": _px(float(x["stop"])),
                    "pct": _num(100 * float(x["pnl"]) / c, 3),
                    "r": _num(float(x["r"]), 3), "bars": int(x["bars"]), "reason": str(x["reason"]),
                    "side": str(x.get("side", "long")),
                    "mfe_r": _num(float(x.get("mfe_r", np.nan)), 3), "mae_r": _num(float(x.get("mae_r", np.nan)), 3),
                    "score": _num(float(x["score"]), 2) if "score" in x else None,  # confluences matched at entry
                    # first bar each R level was reached (engine.R_LEVELS); timing.days_to_target reads these
                    "to_r": {str(k): int(x[f"bars_{k}r"]) for k in engine.R_LEVELS
                             if f"bars_{k}r" in x and np.isfinite(x[f"bars_{k}r"])},
                    "value_traded": value_traded})
    return out


def pct_stats(pct: list[float], min_gain: float) -> dict[str, float | None]:
    wins = [x for x in pct if x > 0]
    return {"avg_trade_pct": _num(statistics.fmean(pct), 2) if pct else None,
            "avg_win_pct": _num(statistics.fmean(wins), 2) if wins else None,
            "hit_min_pct": _num(100 * sum(x >= min_gain for x in pct) / len(pct), 1) if pct else None}


# ── summary ──────────────────────────────────────────────────
def summarize(rows: list[dict[str, Any]], pools: dict[str, dict[str, Any]],
              gates: dict[str, Any] | None = None, min_gain: float | None = None,
              liquid: float | None = None, unit: str = "stocks") -> dict[str, Any]:
    """Aggregates over the stocks that ran. The pooled figures use every out-of-sample trade of every stock.
    `min_gain` (% per trade) adds how many trades reached it; `liquid` (traded value a day) adds the pooled
    expectancy of the stocks at or above it, since illiquid fills are the least believable."""
    gates = gates if gates is not None else yaml.safe_load(
        (ROOT / "config" / "risk.yaml").read_text(encoding="utf-8")).get("backtest_gates", {})
    min_n, min_pf, min_exp = (gates.get("min_trades", 100), gates.get("min_profit_factor", 1.3),
                              gates.get("min_expectancy_r", 0.15))
    ok = [r for r in rows if not r.get("error")]
    traded = [r for r in ok if r["trades"] > 0]
    positive = [r for r in traded if (r["expectancy_r"] or 0) > 0]
    rs = [x for r in ok for x in pools.get(r["symbol"], {}).get("r", [])]
    n = len(rs)
    exp = sum(rs) / n if n else None
    wins = sum(pools.get(r["symbol"], {}).get("wins", 0) for r in ok)
    gross_win, gross_loss = sum(x for x in rs if x > 0), -sum(x for x in rs if x < 0)
    pf = gross_win / gross_loss if gross_loss > 0 else None
    ranked = sorted((r for r in traded if r["trades"] >= RANK_MIN_TRADES and r["expectancy_r"] is not None),
                    key=lambda r: r["expectancy_r"], reverse=True)

    def brief(r: dict[str, Any]) -> dict[str, Any]:
        return {k: r[k] for k in ("symbol", "name", "trades", "expectancy_r", "win_rate_pct", "profit_factor",
                                  "result_id")}
    best = ranked[:5]
    worst = [r for r in reversed(ranked) if r not in best][:5]  # worst first
    pooled_gates = {
        "min_trades": {"threshold": min_n, "value": n, "pass": n >= min_n},
        "min_profit_factor": {"threshold": min_pf, "value": _num(pf, 2), "pass": pf is not None and pf >= min_pf},
        "min_expectancy_r": {"threshold": min_exp, "value": _num(exp, 3), "pass": exp is not None and exp >= min_exp}}
    if not ok:
        verdict = f"no {unit[:-1]} could be tested: all {len(rows)} failed (see the errors)"
    elif n == 0:
        verdict = f"the rules never fired out of sample on any of {len(ok)} {unit}: nothing to judge"
    else:
        head = (f"works on {len(positive)} of {len(traded)} {unit} with trades ({len(ok)} tested); "
                f"pooled OOS expectancy {exp:+.2f}R over {n} trades")
        if exp <= 0:
            verdict = f"{head}: no edge" + (f" (thin sample, the gate needs {min_n} trades)" if n < min_n else "")
        elif n < min_n:
            verdict = f"{head}: positive but too few trades to judge (the gate needs {min_n})"
        elif pooled_gates["min_profit_factor"]["pass"] and pooled_gates["min_expectancy_r"]["pass"]:
            verdict = (f"{head}: clears the pooled expectancy and profit-factor gates; not an edge until "
                       "walk-forward, 2x costs and a forward test pass")
        else:
            verdict = f"{head}: positive but below the gates (needs {min_exp}R and profit factor {min_pf})"
    reject = n >= min_n and not (pooled_gates["min_profit_factor"]["pass"] and pooled_gates["min_expectancy_r"]["pass"])
    pct = [x for r in ok for x in pools.get(r["symbol"], {}).get("pct", [])]
    extra: dict[str, Any] = {}
    if min_gain is not None:
        p = pct_stats(pct, min_gain)
        extra |= {"min_gain_pct": min_gain, "pooled_avg_trade_pct": p["avg_trade_pct"],
                  "pooled_avg_win_pct": p["avg_win_pct"], "pooled_hit_min_pct": p["hit_min_pct"]}
    if liquid is not None:
        liq = [r for r in ok if (r.get("value_traded") or 0) >= liquid]
        lr = [x for r in liq for x in pools.get(r["symbol"], {}).get("r", [])]
        extra |= {"liquid_min_value": liquid, "liquid_stocks": len(liq), "liquid_trades": len(lr),
                  "liquid_expectancy_r": _num(sum(lr) / len(lr), 3) if lr else None}
    return extra | {"stocks_total": len(rows), "stocks_tested": len(ok), "stocks_error": len(rows) - len(ok),
            "stocks_with_trades": len(traded), "stocks_positive": len(positive),
            "positive_share_pct": _num(100 * len(positive) / len(traded), 1) if traded else None,
            "median_expectancy_r": _num(statistics.median(r["expectancy_r"] for r in traded), 3) if traded else None,
            "pooled_trades": n, "pooled_expectancy_r": _num(exp, 3),
            "pooled_win_rate_pct": _num(100 * wins / n, 1) if n else None, "pooled_profit_factor_r": _num(pf, 2),
            "pooled_gates": pooled_gates, "best": [brief(r) for r in best], "worst": [brief(r) for r in worst],
            "verdict": verdict, "verdict_word": "reject" if reject else "iterate"}


# ── pooled detail (the batch's Overview / Performance summary / Analysis tabs) ─────────
# bars held: daily bars for swing and bagger (about a week, a month, a quarter, half a year, a year); hourly bars for
# intraday at 7 bars a session (a day, a week, two weeks, three weeks, longer)
HOLD = {"swing": [(1, 5), (6, 20), (21, 60), (61, 105), (106, None)],  # 106+: the 5-6 month exit window
        "bagger": [(1, 20), (21, 60), (61, 120), (121, 250), (251, 500), (501, None)],
        "intraday": [(1, 7), (8, 35), (36, 70), (71, 105), (106, None)]}
PRICE = {"idx": [200, 500, 2000], "us": [20, 100, 500], "crypto": [0.1, 1, 100]}       # IDR / USD / USDT edges
VALUE = {"idx": [1e9, 5e9, 20e9], "us": [1e8, 1e9, 1e10], "crypto": [1e7, 1e8, 1e9]}  # traded a day
R_BINS = [-3, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3, 5, 10]
WEEKDAY = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def pooled_stats(r: list[float], pct: list[float] | None = None, bars: list[int] | None = None,
                 risk_pct: float = 1.0) -> dict[str, Any]:
    """Figures for one pooled trade list in exit order. The account path compounds `risk_pct` per trade one after
    another, so overlapping positions across stocks are not modelled: read it as the size of the swings, not a P&L."""
    n = len(r)
    if not n:
        return {"trades": 0}
    a = np.asarray(r, dtype=float)
    win, loss = a[a > 0], a[a <= 0]
    eq = np.cumprod(1 + risk_pct / 100 * a)
    dd = eq / np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:] - 1
    streak = longest = 0
    for x in a:
        streak = streak + 1 if x <= 0 else 0
        longest = max(longest, streak)
    out: dict[str, Any] = {
        "trades": n, "win_rate_pct": _num(100 * len(win) / n, 1), "expectancy_r": _num(float(a.mean()), 3),
        "median_r": _num(float(np.median(a)), 3),
        "profit_factor": _num(float(win.sum() / -loss.sum()), 2) if loss.sum() < 0 else None,
        "avg_win_r": _num(float(win.mean()), 3) if len(win) else None,
        "avg_loss_r": _num(float(loss.mean()), 3) if len(loss) else None,
        "below_minus_1r_pct": _num(100 * float((a < -1).mean()), 1), "max_consec_losses": longest,
        "return_pct": _num(100 * float(eq[-1] - 1), 1), "max_drawdown_pct": _num(100 * float(dd.min()), 1)}
    if pct:
        p = np.asarray(pct, dtype=float)
        out |= {"avg_trade_pct": _num(float(p.mean()), 2), "avg_win_pct": _num(float(p[p > 0].mean()), 2) if (p > 0).any() else None,
                "avg_loss_pct": _num(float(p[p <= 0].mean()), 2) if (p <= 0).any() else None,
                "best_trade_pct": _num(float(p.max()), 2), "worst_trade_pct": _num(float(p.min()), 2)}
    if bars:
        out["avg_bars"] = _num(float(np.mean(bars)), 1)
    return out


def demo_account(trades: list[dict[str, Any]], equity0: float, lot: int, market: str,
                 risk: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """One paper account (Rp 100 jt for IDX, $10,000 for US) taking the pooled out-of-sample trades in time order under
    config/risk.yaml: 1% risk a trade, 20% max position, 5% max open risk, the market bucket cap and no leverage
    (open positions cannot cost more than the balance). Each position is sized on the realized balance at its entry,
    rounded down to whole lots, and earns the trade's own net % (fees and slippage in). A trade that does not fit is
    skipped. Not modelled: the daily-loss stop and the same-cluster limit; the 15% drawdown halt is reported, not
    applied. Which of several same-time entries gets the room changes the result a lot (round 14.5: one IDX book read
    +190% in symbol order, +117% at the median of 50 orders), so the account runs ORDERS seeded orders of same-time
    entries and returns the median run, with the 5th and 95th percentile return and drawdown beside it. None when no
    trade carries its stop (jobs saved before this)."""
    risk = risk if risk is not None else yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))
    acct, pos = risk.get("account", {}), risk.get("position", {})
    risk_frac = float(acct.get("risk_per_trade_pct", 1.0)) / 100
    max_open = float(acct.get("max_open_risk_pct", 100)) / 100
    halt = acct.get("drawdown_halt_pct")
    max_pos = float(pos.get("max_position_pct", 100)) / 100
    b = risk.get("buckets", {})
    # shortcut: crypto uses majors + alts as one cap (the account does not track buckets per coin); split it if a
    # crypto batch ever leans on the cap
    bucket = (float(b.get("crypto_majors", 100)) + float(b.get("crypto_alts", 0)) if market == "crypto"
              else float(b.get(f"{market}_stocks", 100))) / 100
    ts = [t for t in trades if t.get("stop") is not None and t["entry"] != t["stop"]]  # crypto trades both sides
    if not ts:
        return None
    ts.sort(key=lambda t: (t["entry_time"], t["exit_time"], t["pct"], t["entry"], t["stop"]))  # never by name
    runs = []
    for seed in range(ORDERS):
        rng = random.Random(seed)
        runs.append(_walk(sorted(ts, key=lambda t: (t["entry_time"], rng.random())), equity0, lot, market, risk_frac,
                          max_open, halt, max_pos, bucket))
    runs.sort(key=lambda r: r["return_pct"])
    out = runs[len(runs) // 2]
    rets, dds = [r["return_pct"] for r in runs], [r["max_drawdown_pct"] for r in runs]
    return out | {"orders": ORDERS, "return_p5": _num(float(np.percentile(rets, 5)), 2),
                  "return_p95": _num(float(np.percentile(rets, 95)), 2),
                  "drawdown_p5": _num(float(np.percentile(dds, 5)), 1), "drawdown_p95": _num(float(np.percentile(dds, 95)), 1)}


def _walk(ts: list[dict[str, Any]], equity0: float, lot: int, market: str, risk_frac: float, max_open: float,
          halt: Any, max_pos: float, bucket: float) -> dict[str, Any]:
    """One account through `ts` in the order given (see demo_account)."""
    balance, peak, max_dd, halt_at = equity0, equity0, 0.0, None
    open_: list[dict[str, Any]] = []
    curve: list[dict[str, float]] = []
    taken = skipped = 0

    def close_until(t: int, inclusive: bool) -> None:
        nonlocal balance, peak, max_dd, halt_at
        for p in sorted((p for p in open_ if p["exit_time"] < t or (inclusive and p["exit_time"] == t)),
                        key=lambda p: p["exit_time"]):
            open_.remove(p)
            balance += p["cost"] * p["pct"] / 100
            peak = max(peak, balance)
            dd = 100 * (balance / peak - 1)
            max_dd = min(max_dd, dd)
            if halt is not None and halt_at is None and -dd >= float(halt):
                halt_at = p["exit_time"]
            if curve and curve[-1]["t"] == p["exit_time"]:  # one point per exit time: the chart needs rising times
                curve[-1]["v"] = _num(balance, 0)
            else:
                curve.append({"t": p["exit_time"], "v": _num(balance, 0)})

    for t in ts:
        close_until(t["entry_time"], inclusive=False)  # an exit at this same open frees its cash after the entry
        per_share = abs(t["entry"] - t["stop"])
        used = sum(p["cost"] for p in open_)
        risk_room = max_open * balance - sum(p["risk"] for p in open_)
        qty = min(risk_frac * balance, risk_room) / per_share
        qty = min(qty, max_pos * balance / t["entry"], (min(bucket * balance, balance) - used) / t["entry"])
        qty = np.floor(max(qty, 0) / lot) * lot if lot >= 1 else max(qty, 0)  # lot 0: fractional coins
        if qty <= 0:
            skipped += 1
            continue
        taken += 1
        open_.append({"exit_time": t["exit_time"], "cost": qty * t["entry"], "risk": qty * per_share, "pct": t["pct"]})
    close_until(max(p["exit_time"] for p in open_) if open_ else 0, inclusive=True)
    return {"start": equity0, "end": _num(balance, 0), "currency": MARKETS[market]["currency"],
            "return_pct": _num(100 * (balance / equity0 - 1), 2), "max_drawdown_pct": _num(max_dd, 1),
            "taken": taken, "skipped": skipped, "halt_pct": halt, "halt_at": halt_at,
            "first": ts[0]["entry_time"], "last": max(t["exit_time"] for t in ts),
            "curve": [{"t": ts[0]["entry_time"], "v": equity0}, *(p for p in curve if p["t"] > ts[0]["entry_time"])]}


def _bands(edges: list[float], fmt) -> list[tuple[str, float, float]]:
    lo = [-np.inf, *edges]
    hi = [*edges, np.inf]
    return [(f"< {fmt(h)}" if a == -np.inf else f">= {fmt(a)}" if h == np.inf else f"{fmt(a)}-{fmt(h)}", a, h)
            for a, h in zip(lo, hi, strict=True)]


def _group(trades: list[dict[str, Any]], key, order: list[str] | None = None) -> list[dict[str, Any]]:
    g: dict[str, list[dict[str, Any]]] = {}
    for t in trades:
        k = key(t)
        if k is not None:
            g.setdefault(k, []).append(t)
    labels = [k for k in (order or sorted(g)) if k in g]
    out = []
    for k in labels:
        rs, ps = [t["r"] for t in g[k]], [t["pct"] for t in g[k]]
        out.append({"label": k, "trades": len(rs), "expectancy_r": _num(statistics.fmean(rs), 3),
                    "win_rate_pct": _num(100 * sum(x > 0 for x in rs) / len(rs), 1),
                    "avg_trade_pct": _num(statistics.fmean(ps), 2)})
    return out


def detail(rows: list[dict[str, Any]], pools: dict[str, dict[str, Any]], mode: str, market: str,
           risk_pct: float, lot: int = 1) -> tuple[dict[str, Any], list[dict[str, Any]], list[float]]:
    """(detail, OOS trades, IS R values). Gates and verdict come from metrics.gates / metrics.verdict, the same code
    a single backtest uses, fed with pooled figures: OOS trades, profit factor and expectancy over every stock's
    out-of-sample trades, drawdown of the pooled 1%-risk path, OOS/IS ratio of pooled expectancy, and the
    trade-weighted 2x-cost expectancy of each stock's own 2x-cost run."""
    ok = [r for r in rows if not r.get("error")]
    trades = sorted((t for r in ok for t in pools.get(r["symbol"], {}).get("trades", [])), key=lambda t: t["exit_time"])
    is_r = [x for r in ok for x in pools.get(r["symbol"], {}).get("is_r", [])]
    x2 = [pools[r["symbol"]]["x2"] for r in ok if r["symbol"] in pools and pools[r["symbol"]]["x2"][0] is not None]
    x2_n = sum(n for _, n in x2)
    x2_exp = sum(e * n for e, n in x2) / x2_n if x2_n else None
    gate2 = [p.get("x2_oos", p["x2"]) for r in ok if (p := pools.get(r["symbol"]))]  # the gate: out-of-sample trades only
    gate2 = [(e, n) for e, n in gate2 if e is not None and n]
    x2_gate = sum(e * n for e, n in gate2) / sum(n for _, n in gate2) if gate2 else None
    oos = pooled_stats([t["r"] for t in trades], [t["pct"] for t in trades], [t["bars"] for t in trades], risk_pct)
    is_ = pooled_stats(is_r, risk_pct=risk_pct)
    # unrounded figures: 0.1496R is under a 0.15R gate, and trades without one loser have no profit factor, not a zero one
    rs = [t["r"] for t in trades]
    won, lost = sum(x for x in rs if x > 0), -sum(x for x in rs if x < 0)
    raw = {"expectancy_r": statistics.fmean(rs), "profit_factor": won / lost if lost else math.inf if won else 0.0} if rs else {}
    g = metrics.gates({**oos, "profit_factor": 0, **raw},
                      is_, {"expectancy_r": x2_gate} if x2_gate is not None else None)
    equity: list[dict[str, float]] = []
    level = 1.0
    for t_, grp in pd.Series([t["r"] for t in trades], index=[t["exit_time"] for t in trades]).groupby(level=0):
        level *= float(np.prod(1 + risk_pct / 100 * grp.to_numpy()))
        equity.append({"t": int(t_), "v": _num(100 * level, 3)})  # an account of 100, one point per exit time
    def ymd(t: dict[str, Any]) -> datetime:
        return datetime.fromtimestamp(t["entry_time"], UTC)
    hold = [(f"{a}+" if b is None else f"{a}-{b}", a, b) for a, b in HOLD[mode]]
    money = (lambda v: f"{v / 1e9:g} bn") if market == "idx" else (lambda v: f"{v / 1e6:g} M" if v < 1e9 else f"{v / 1e9:g} bn")
    price = _bands(PRICE[market], lambda v: f"{v:g}")
    value = _bands(VALUE[market], money)
    hist = np.histogram(np.clip([t["r"] for t in trades], R_BINS[0], R_BINS[-1]), bins=R_BINS)[0] if trades else []
    breakdown = {
        "year": _group(trades, lambda t: str(ymd(t).year)),
        "weekday": _group(trades, lambda t: WEEKDAY[ymd(t).weekday()], list(WEEKDAY)),
        "reason": _group(trades, lambda t: t["reason"]),
        "hold": _group(trades, lambda t: next(lb for lb, a, b in hold if t["bars"] >= a and (b is None or t["bars"] <= b)),
                       [lb for lb, _, _ in hold]),
        "price": _group(trades, lambda t: next(lb for lb, a, b in price if a <= t["entry"] < b), [lb for lb, _, _ in price]),
        "value": _group(trades, lambda t: None if t["value_traded"] is None else
                        next(lb for lb, a, b in value if a <= t["value_traded"] < b), [lb for lb, _, _ in value]),
    }
    return ({"stats": {"is": is_, "oos": oos, "x2_expectancy_r": _num(x2_exp, 3) if x2_exp is not None else None},
             "gates": g, "verdict": metrics.verdict(g), "risk_pct": risk_pct, "equity": equity,
             "demo": demo_account(trades, MARKETS[market]["equity"], 0 if market == "crypto" else max(int(lot), 1),
                                  market),
             "breakdown": breakdown, "r_hist": [{"lo": R_BINS[i], "hi": R_BINS[i + 1], "trades": int(c)}
                                                for i, c in enumerate(hist)]}, trades, is_r)


# ── report ───────────────────────────────────────────────────
def _c(v: Any, nd: int = 2) -> str:
    return "" if v is None else f"{v:,.{nd}f}" if isinstance(v, float) else str(v)


def write_report(job: dict[str, Any]) -> str:
    s, c = job["summary"], job["costs"]
    mk = job.get("market", "idx")  # jobs saved before NASDAQ were all IDX
    m = MARKETS[mk]
    day = datetime.now(UTC).strftime("%Y-%m-%d")
    safe = re.sub(r"[/\\:]", "-", job["name"])
    title = f"{day} {safe} {m['prefix']} {job['universe']} {job['mode']}"
    rows = [r for r in job["rows"] if not r["error"]]
    errs = [r for r in job["rows"] if r["error"]]
    days = "days (coins trade every day)" if job.get("market") == "crypto" else "trading days"
    stop = (f"min(strategy's own time stop, {job['cap_days']} {days})" if job.get("cap_days")
            else "the strategy's own time stop only (no cap)")
    if job.get("soft_days"):
        stop += f"; from {job['soft_days']} {days.split(' ')[0]} it exits on the first close in profit"
    head = (f"Spec `{job['spec']}` · {job['mode']} mode ({job['tf']} bars, holding capped at {stop}) · universe "
            f"{job['universe']}, {job['total']} {'coins' if mk == 'crypto' else 'stocks'} · data from {job['start']} "
            f"({'the exchange public candles, funding charged' if mk == 'crypto' else 'Yahoo, dividend-adjusted'}) · costs: "
            f"buy {c['buy_fee_pct']}% / sell {c['sell_fee_pct']}% / slippage "
            f"{format(c['slippage_ticks'], 'g') + ' tick' if c.get('slippage_ticks') else str(c['slippage_bps']) + ' bps'} · lot "
            f"{c['lot_size']:g} · {'long and short' if mk == 'crypto' else 'long only'} · account {m['currency']} {m['equity']:,} · out-of-sample = "
            + (f"every trade entered from {job['oos']}." if isinstance(job["oos"], str)
               else f"last {int(job['oos'] * 100)}% of each stock's bars."))
    L = ["---", "type: backtest", f'strategy: "[[{job["name"]}]]"', f"symbols: [{m['prefix']} {job['universe']}]",
         f"timeframe: {job['tf']}", f"period: {job['start']} → latest closed bar", "engine: native batch",
         f"verdict: {(s or {}).get('verdict_word', 'iterate')}", f"tags: [backtest, {mk}, batch]", "source: edgewise",
         f"updated: {day}", "---", f"# {title}", "",
         f"**Pooled result: {(s or {}).get('verdict', 'no result')}**", "", head, ""]
    if s:
        L += ["## Summary", "", "| Measure | Value |", "|---|---|",
              (f"| Stocks tested / with OOS trades / positive OOS expectancy | {s['stocks_tested']} / "
               f"{s['stocks_with_trades']} / {s['stocks_positive']} |"),
              f"| Positive share of stocks with trades | {_c(s['positive_share_pct'], 1)}% |",
              f"| Median OOS expectancy (R) | {_c(s['median_expectancy_r'], 3)} |",
              f"| Pooled OOS trades | {s['pooled_trades']} |",
              f"| Pooled OOS expectancy (R) | {_c(s['pooled_expectancy_r'], 3)} |",
              f"| Pooled OOS win rate | {_c(s['pooled_win_rate_pct'], 1)}% |",
              f"| Pooled OOS profit factor (in R) | {_c(s['pooled_profit_factor_r'])} |",
              f"| Average trade, % of the position (net) | {_c(s.get('pooled_avg_trade_pct'))} |",
              f"| Average winner, % of the position (net) | {_c(s.get('pooled_avg_win_pct'))} |",
              (f"| Trades reaching the {_c(s.get('min_gain_pct'), 0)}% minimum | {_c(s.get('pooled_hit_min_pct'), 1)}% |"
               if s.get("min_gain_pct") is not None else "| Trades reaching the minimum | |"),
              *([(f"| Liquid stocks only (≥ {s['liquid_min_value'] / 1e9:,.0f} bn a day): stocks / trades / "
                  f"expectancy (R) | {s['liquid_stocks']} / {s['liquid_trades']} / {_c(s['liquid_expectancy_r'], 3)} |")]
                if s.get("liquid_min_value") else []), "",
              ("## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest "
               "gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)"), ""]
        d = job.get("detail") or {}
        gates = d.get("gates") or s["pooled_gates"]  # jobs from before 2026-11-25 have only the 3 pooled gates
        if d.get("verdict"):
            passed = sum(bool(v["pass"]) for v in gates.values())
            L += [f"**Verdict: {d['verdict']}**, {passed} of {len(gates)} gates passed.", ""]
        L += ["| Gate | Threshold | Value | Pass |", "|---|---|---|---|"]
        L += [f"| {k} | {_c(v['threshold'])} | {_c(v['value'])} | {'✅' if v['pass'] else '❌'} |"
              for k, v in gates.items()]
        if dm := d.get("demo"):
            L += ["", "## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)", "",
                  (f"{dm['currency']} {dm['start']:,.0f} → **{dm['end']:,.0f}** ({_c(dm['return_pct'])}%), max drawdown "
                   f"{_c(dm['max_drawdown_pct'], 1)}%, {dm['taken']} trades taken, {dm['skipped']} skipped for no room."
                   + (f" Hit the {dm['halt_pct']}% drawdown halt on "
                      f"{datetime.fromtimestamp(dm['halt_at'], UTC):%Y-%m-%d}; the rules pause trading there."
                      if dm.get("halt_at") else ""))]
        for title_, key in (("Best 5", "best"), ("Worst 5", "worst")):
            L += ["", f"## {title_} by OOS expectancy (stocks with at least {RANK_MIN_TRADES} OOS trades)", "",
                  "| Symbol | Trades | Win % | PF | Expectancy (R) |", "|---|---|---|---|---|"]
            L += [(f"| {r['symbol']} | {r['trades']} | {_c(r['win_rate_pct'], 1)} | {_c(r['profit_factor'])} | "
                   f"{_c(r['expectancy_r'], 3)} |") for r in s[key]]
    L += ["", "## Per stock (out-of-sample unless marked IS)", "",
          ("| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict "
           "| Result id |"),
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    L += [(f"| {r['symbol']} | {r['name']} | {r['bars']} | {r['trades']} | {_c(r['win_rate_pct'], 1)} | "
           f"{_c(r['profit_factor'])} | {_c(r['expectancy_r'], 3)} | {_c(r['expectancy_r_is'], 3)} | "
           f"{_c(r['return_pct'])} | {_c(r['max_drawdown_pct'], 1)} | {r['gates_passed']}/{r['gates_total']} | "
           f"{r['verdict']} | `{r['result_id']}` |") for r in rows]
    if errs:
        L += ["", "## Not tested", ""] + [f"- {r['symbol']}: {r['error']}" for r in errs]
    L += ["", "## Caveats", "",
          (f"- **Survivorship bias.** {job['universe']} is today's list ("
           + ("Yahoo's Jakarta listing via the IDX Brief's cache" if job["universe"] == "All IDX"
              else f"config/universe/{m['universe']}.csv" if job["universe"] != "custom" else "your own list")
           + "). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward."),
          ("- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely "
           "makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they "
           "are not independent."),
          (f"- **Do not pick winners from the table.** The best 5 of {job['total']} are partly luck. A strategy is "
           "not an edge until it passes the gates and a forward test.")]
    if mk == "idx":
        L += [(f"- **Slippage is {format(c['slippage_ticks'], 'g')} tick (fraksi harga) a fill**, the tick of the "
               "price's band (a median 48-61 bps of price on 2018-2026 entries). Yahoo's dividend-adjusted prices are "
               "not tick-aligned, so fills are not rounded to the tick.") if c.get("slippage_ticks") else  # D-182
              ("- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange "
               "tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all "
               "45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost "
               "more than this run charges."),
              (f"- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on "
               f"{job['tf']} bars (they count bars, not days)."),
              ("- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at "
               "any size.")]
    elif mk == "crypto":
        L += [("- **Spot bars stand in for perpetuals.** Costs: the tested symbol's taker fee each side (spot, or the perp fee for `.P`), slippage 2 bps on BTC and "
               "ETH and 10 bps on every other coin, and funding of 0.01% of the position per 8 hours held, charged to "
               "longs and shorts alike (Binance's base rate; real funding swings and often pays shorts, but a squeeze "
               "can charge them far more)."),
              ("- **Long and short.** Both sides of the strategy trade. Leverage is not modelled: a position is sized "
               "by `config/risk.yaml` (1% risk, 20% max position) on an unlevered $10,000 account."),
              ("- **Survivorship.** The coins are today's 40 most traded Binance coins with a coin perpetual. Coins that "
               "died or were delisted are missing from the past, which flatters longs and hurts shorts."),
              f"- **Bars**: {job['tf']} bars, 24/7 in UTC; the rule windows count bars."]
    else:
        L += [("- **Costs are thin.** `config/markets.yaml` charges no US commission (a placeholder; most US brokers "
               "charge none, the small SEC/FINRA sell fees are not charged) and 2 bps slippage per fill."),
              (f"- **Long only**: shorts are removed because borrow fees and short availability are not modelled. The "
               f"rule windows run unchanged on {job['tf']} bars (they count bars, not days)."),
              "- **Regular hours only**: Yahoo's hourly US bars skip pre- and post-market, so overnight gaps open the day."]
    if job.get("filter", "none") == "clean":
        L += [("- **Filter: clean.** Entries were skipped on bars where the stock failed "
               f"`config/screener.yaml → backtest_filter.{mk}` (price, value traded, a zero-volume session, a pump or its "
               "dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not "
               "tested at all; that judgement was made today, so it carries some lookahead.")]
    else:
        L += ["- **Filter: none.** Every bar of every stock could trade, junk included."]
    L += ["- **Last bar**: a bar still forming when the job ran is dropped.", "",
          "## What we learned", "", "- ", ""]
    report.VAULT_BT.mkdir(parents=True, exist_ok=True)
    note = report.VAULT_BT / f"{title}.md"
    note.write_text("\n".join(L), encoding="utf-8")
    return report._rel(note)


# ── jobs ─────────────────────────────────────────────────────
def _save_trades(job_id: str, trades: list[dict[str, Any]], is_r: list[float]) -> None:
    TRADES_DIR.mkdir(parents=True, exist_ok=True)
    path = TRADES_DIR / f"{job_id}.json"
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")
    tmp.write_text(json.dumps(sanitize({"trades": trades, "is_r": is_r}), allow_nan=False), encoding="utf-8")
    tmp.replace(path)


def get_trades(job_id: str) -> dict[str, Any] | None:
    """{"trades": pooled OOS trades in exit order, "is_r": in-sample R values}, or None (unknown or older job)."""
    if not JOB_ID_RE.fullmatch(job_id):
        return None
    try:
        return json.loads((TRADES_DIR / f"{job_id}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _persist(job: dict[str, Any]) -> None:
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    path = BATCH_DIR / f"{job['job_id']}.json"
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")  # readers never see a half-written file
    tmp.write_text(json.dumps(sanitize(job), allow_nan=False), encoding="utf-8")
    tmp.replace(path)


def _run_job(job: dict[str, Any], spec: StrategySpec, universe: list[tuple[str, str]], progress: bool = False) -> None:
    """`progress`: save the job file every PROGRESS_SECONDS while it runs (the detached worker; the server reads it)."""
    saved = time.monotonic()
    order = {sym: i for i, (sym, _) in enumerate(universe)}
    pools: dict[str, dict[str, Any]] = {}
    skip = pumps.reviewed(job.get("market", "idx")) if job["filter"] == "clean" else {}
    if job.get("market", "idx") in breadth.TZ and breadth.used_by(spec.raw):
        with suppress(Exception):  # a failed refresh leaves the old table; bars past its end read NaN and block entries
            breadth.ensure(job.get("market", "idx"))

    def work(sym: str, name: str) -> tuple[dict[str, Any], dict[str, Any]]:
        with _SLOTS:
            return run_one(spec, job["mode"], sym, name, job["start"], job["oos"], job["job_id"], job["filter"], skip,
                           job.get("end"))
    try:
        with ThreadPoolExecutor(MAX_WORKERS) as ex:
            futures = [ex.submit(work, s, n) for s, n in universe]
            for f in as_completed(futures):
                try:
                    row, pool = f.result()
                except SourceDown:
                    for g in futures:  # stocks not started yet never ask the source
                        g.cancel()
                    raise
                with _LOCK:
                    job["rows"].append(row)
                    job["done"] += 1
                pools[row["symbol"]] = pool
                if progress and time.monotonic() - saved >= PROGRESS_SECONDS:
                    _persist(job)
                    saved = time.monotonic()
        rows = sorted(job["rows"], key=lambda r: order[r["symbol"]])
        summary = summarize(rows, pools, min_gain=float(MODES[job["mode"]]["min_gain_pct"]),
                            liquid=LIQUID_VALUE.get(job.get("market", "idx")),
                            unit="coins" if job.get("market") == "crypto" else "stocks")
        risk_pct = float(spec.risk.get("risk_per_trade_pct", 1.0))
        info, trades, is_r = detail(rows, pools, job["mode"], job.get("market", "idx"), risk_pct,
                                    int(job["costs"].get("lot_size") or 1))
        _save_trades(job["job_id"], trades, is_r)
        with _LOCK:
            job["rows"], job["summary"], job["detail"] = rows, summary, info
        report_path = write_report(job)  # before the status: a reader that sees "done" must also see the report
        with _LOCK:
            job["report"] = report_path
            if summary["stocks_tested"] == 0:
                first = next((r["error"] for r in rows if r["error"]), "no result")
                job["status"], job["error"] = "error", f"No stock could be tested. First error: {first}"
            else:
                job["status"] = "done"
    except SourceDown as e:
        job["status"], job["error"] = "error", f"Stopped after {job['done']} of {job['total']} stocks: {e}"
    except Exception as e:  # noqa: BLE001 - the job must end in a state the UI can show
        job["status"], job["error"] = "error", f"{type(e).__name__}: {str(e)[:240]}"
    finally:
        job["finished"] = int(time.time())
        try:
            _persist(job)
        except OSError as e:  # the job stays readable from memory until the server restarts
            job["error"] = job["error"] or f"could not save the job: {e}"


def start_job(spec: StrategySpec, mode: str, universe: list[tuple[str, str]], label: str,
              start: str | None = None, oos: float | str = 0.3, filter_: str = "clean", end: str | None = None) -> str:
    """Start a batch in the background and return its id. `end` (YYYY-MM-DD, exclusive): see run_one. `oos`: the last
    share of each stock's bars, or a date (YYYY-MM-DD) from which every entry is out of sample (metrics.split_is_oos)."""
    if mode not in MODES:
        raise BatchInputError(f"mode must be one of {', '.join(MODES)}.")
    if filter_ not in ("clean", "none"):
        raise BatchInputError("filter must be 'clean' (skip junk while testing) or 'none' (every bar of every stock).")
    probe = stock_spec(spec, mode, universe[0][0], None)
    job_id = uuid.uuid4().hex[:12]
    job = {"job_id": job_id, "spec": spec.path.relative_to(ROOT).as_posix() if spec.path else "", "name": spec.name,
           "market": probe.market, "mode": mode, "filter": filter_, "tf": probe.timeframe, "universe": label,
           "start": effective_start(mode, start), "end": end, "rules": rules_key(spec),
           "oos": oos, "cap_days": MODES[mode]["cap_days"], "soft_days": MODES[mode]["soft_days"], "costs": dataclasses.asdict(engine.Costs.from_spec(probe)),
           "status": "running", "done": 0, "total": len(universe), "rows": [], "summary": None, "report": None,
           "error": None, "started": int(time.time()), "finished": None}
    if DETACH and job["spec"]:
        job["symbols"] = [list(x) for x in universe]  # the worker reads its universe from the job file
        _persist(job)
        BATCH_DIR.mkdir(parents=True, exist_ok=True)
        with (BATCH_DIR / f"{job_id}.log").open("w", encoding="utf-8") as log:  # the worker's own crash output
            # -W ignore: yfinance's pandas deprecation warnings filled 115 KB per 45 stocks and buried the crash line
            proc = subprocess.Popen(
                [sys.executable, "-W", "ignore", "-c", f"from edgewise.backtest.batch import _worker; _worker({job_id!r})"],
                cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                start_new_session=True)  # own session: a server restart does not signal it
        # reap it when it ends: an unreaped child stays a zombie, and a zombie's pid still answers os.kill(pid, 0)
        threading.Thread(target=proc.wait, daemon=True, name=f"batch-reap-{job_id}").start()
        return job_id
    with _LOCK:
        _JOBS[job_id] = job
    threading.Thread(target=_run_job, args=(job, spec, universe), daemon=True, name=f"batch-{job_id}").start()
    return job_id


def _worker(job_id: str) -> None:
    """Entry point of a detached batch process (start_job): runs the job and saves its progress to the job file."""
    job = json.loads((BATCH_DIR / f"{job_id}.json").read_text(encoding="utf-8"))
    job["pid"] = os.getpid()
    _persist(job)
    try:
        spec = load_spec(ROOT / job["spec"])
    except Exception as e:  # noqa: BLE001 - the file changed or broke after the start: end the job, do not hang it
        job |= {"status": "error", "error": f"could not read {job['spec']}: {e}"[:300], "finished": int(time.time())}
        _persist(job)
        return
    _run_job(job, spec, [(s, n) for s, n in job["symbols"]], progress=True)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:  # exists, owned by someone else
        return True
    return True


def _settle(job: dict[str, Any]) -> dict[str, Any]:
    """A saved job still marked running whose worker is gone (killed, crashed, the Mac restarted) is an error, not a
    progress bar that never moves. No pid yet: the worker has STARTUP_SECONDS to write one.
    shortcut: a reused pid would read as alive; upgrade to a heartbeat time if that ever shows up."""
    if job.get("status") != "running":
        return job
    pid = job.get("pid")
    if (pid and not _alive(int(pid))) or (not pid and time.time() - job.get("started", 0) > STARTUP_SECONDS):
        log = BATCH_DIR / f"{job['job_id']}.log"
        tail = log.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-1:] if log.exists() else []
        job |= {"status": "error", "finished": int(time.time()),
                "error": (f"The run stopped at {job.get('done', 0)} of {job.get('total')} stocks: its process ended"
                          + (f" ({tail[0][:200]})" if tail else "") + ". Run it again.")}
        try:
            _persist(job)
        except OSError:
            pass
    return job


def get_job(job_id: str) -> dict[str, Any] | None:
    """A snapshot of the job: from memory while an in-process run goes, else from its saved file (which a detached
    worker updates as it goes)."""
    with _LOCK:
        if job_id in _JOBS:
            return copy.deepcopy(_JOBS[job_id])
    if not JOB_ID_RE.fullmatch(job_id):
        return None
    try:
        return _settle(json.loads((BATCH_DIR / f"{job_id}.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None


def list_jobs(limit: int = 200, spec: str | None = None) -> list[dict[str, Any]]:
    """Recent jobs, newest first (running ones from memory, finished ones from disk), optionally one spec's only. Each
    row carries what a history list shows: gates and verdict (from `detail`; older jobs have none), pooled out-of-sample
    trades and expectancy, universe, mode and filter."""
    with _LOCK:
        jobs = {k: copy.deepcopy(v) for k, v in _JOBS.items()}
    for p in sorted(BATCH_DIR.glob("*.json")):
        if p.stem not in jobs:
            try:
                jobs[p.stem] = _settle(json.loads(p.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                continue  # one unreadable file must not hide the rest
    rows = []
    for j in jobs.values():
        if spec and j.get("spec") != spec:
            continue
        sm, d = j.get("summary") or {}, j.get("detail") or {}
        g = d.get("gates") or {}
        rows.append({"job_id": j["job_id"], "spec": j["spec"], "name": j["name"], "market": j.get("market", "idx"),
                     "filter": j.get("filter", "none"), "mode": j["mode"], "tf": j.get("tf"), "universe": j["universe"],
                     "status": j["status"], "done": j["done"], "total": j["total"], "verdict": sm.get("verdict"),
                     "verdict_word": d.get("verdict") or sm.get("verdict_word"),
                     "gates_passed": sum(bool(v["pass"]) for v in g.values()) if g else None,
                     "gates_total": len(g) or None, "pooled_trades": sm.get("pooled_trades"),
                     "pooled_expectancy_r": sm.get("pooled_expectancy_r"), "started": j["started"],
                     "finished": j.get("finished")})
    return sorted(rows, key=lambda r: r["started"] or 0, reverse=True)[:limit]