"""Screener scan (the Screener popup's Run): which symbols line up with a live strategy right now, graded as a trade.

    scan(market, kind, venue)   one pass; returns the ranked rows (no AI, free data)
    start(market, kind, venue)  the same in its own process (the API restarts on any saved .py file); returns a job id
    get(job_id), latest(...)    the job file: progress while running, rows when done

Markets and bars (closed bars only; a bar still forming is dropped):
- idx: every IDX stock in the Brief's daily panel that traded on any of the last IDX_TRADED sessions, on daily bars
  (swing) and on 1h bars (intraday) (Rassam, 2026-12-13: "all ihsg stocks", about 840 of 983). A stock with no trade
  on its last bar is skipped: the panel fills a missed day with a flat zero-volume bar, and an hourly series that ends
  before the others is halted or late. The relative-strength benchmark stays the median of stocks trading at least
  IDX_LIQUID a day, as config/screener.yaml describes it. Every row whose entry fired is kept past MAX_ROWS, so the
  IDX forward bot sees all of them.
- us: the S&P 500, the Nasdaq-100 + the US watchlist on daily bars (swing); the US_INTRADAY_TOP most traded on 1h bars (intraday).
- crypto: every coin USDT perpetual on Binance and Bybit together ("all", the default; or one of them) that traded
  today, from the exchanges' live lists. A coin on both is checked once, on one venue's candles (crypto.merge), on each
  strategy's own bar size. With no live strategy of the kind, the best retired ones are used instead and every row is
  `watch_only`: capped at D, never an alert (watch.py).
Kinds: intraday = strategies labelled intraday (lower timeframes, short holds); swing = swing and bagger strategies.

A symbol is listed when MOST of a strategy's conditions hold on the last closed bar: at least MIN_SHARE of its entry
rules and confluences together (Rassam, 2026-11-28: "dont have to align with all of the confluences, just most of
them"); crypto at CRYPTO_MIN_SHARE (60% since 2026-12-13), its event rules only when they fire. `fired` marks the rows where the strategy's full entry is true; the others show what is missing. Each row
carries the strategy's own stop and target, the six chart checks of the Screener hunt, and a trade grade and risk level
(tradegrade.py). Crypto rows follow the R:R rule in tradegrade.crypto_rr: under 1R never listed, under 2R (or a
near-miss swing under 3R) capped at D; a trailing exit is judged by its backtest hit rates at 1R, 2R and 3R. Paper only: nothing here places an order.

A strategy that enters on a buy stop (`entry.stop`; IDX daily bars only, D-165) is planned from its order: `plan.entry`
is one tick above the last bar's high, the stop and target keep the signal's distances from there, and
`plan.entry_stop` says how many sessions the order lives. The paper broker places it as a stop order, never at market.

Crypto scans also carry limit-entry plans (limits.py): `plan.limit` beside each setup's market plan, and `coins`, a long
and a short limit plan for every coin. Both come from the candles the scan already read. A limit plan never changes a
row's grade, its rank or an alert.

Crypto setups are listed in the order of the day's coin ranking (coin_rank.py, round 22): the same rows as `rank` keeps, best-ranked coin
first, each with its place, grade, measured chance and reasons in `coin_rank`. The bot goes by score, not by this order.
IDX swing setups are listed in the order of the day's stock ranking (idx_order.py, round 22), again the same rows, with `stock_rank` beside
each. The hourly IDX list keeps `rank`'s order: nothing was found for holds of a day.
"""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.core.jsonsafe import sanitize
from lemma.data import binance_budget
from lemma.screener import CACHE, coin_rank, idx_order, limits, tradegrade

ROOT = Path(__file__).resolve().parents[3]
JOBS = CACHE / "scans"
MARKETS, KINDS, VENUES = ("idx", "us", "crypto"), ("intraday", "swing"), ("all", "binance", "bybit")
MIN_SHARE = 0.7            # "most" of a strategy's conditions
CRYPTO_MIN_SHARE = 0.6     # crypto: 60% (Rassam, 2026-12-13: the 70% list was empty on most days)
# event rules: a near miss (a coin that is not a new listing, no delisting notice) can never fire, so list them fired only
EVENT_RULES = {"strategies/crypto-listing-decay-short.yaml", "strategies/crypto-delisting-notice-short.yaml"}
MAX_ROWS, PER_SYMBOL = 60, 2
IDX_TRADED = 20            # sessions: a stock that traded on any of them is scanned (every IHSG stock, 2026-12-13)
IDX_LIQUID = 1e9           # Rp a day (median of 20 sessions): the relative-strength benchmark's stocks
US_INTRADAY_TOP = 80
BARS = 499                 # candles per crypto request (Binance weight 2 under 500)
TF_SECONDS = {"5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "2h": 7200, "4h": 14_400, "1d": 86_400}
BYBIT_TF = {"5m": "5", "15m": "15", "30m": "30", "1h": "60", "2h": "120", "4h": "240", "1d": "D"}
# what the point-in-time perp test found for the watch-only strategies used on 2026-11-29 (D-119)
# Why the watch-only list is watch only, by kind (it is a different set of retired strategies for each).
WATCH_EVIDENCE = {
    "intraday": "ICT Sweep CISD POI v2 on perp data 2020 to Oct 2026 (round 15, 122,052 trades) lost 0.10R a trade in "
                "2020-22 and 0.14R in 2023-26 after costs; no regime, hour or volatility gate turned it positive.",
    "swing": "Round 15 (13 Dec 2026): Crash Rebound v2 made +0.405R a trade on 2022-26 daily bars, but ten market-wide "
             "crash days carry all of it; Donchian and Squeeze made +0.01R to +0.12R. None passes the paper-route rule.",
}
STALE_RUN = 900            # a job file not written for this long while "running" is reported as stopped (awake time);
                           # one started by this process is seen at once when its process ends (_PROCS)
SLEPT = 60                 # a scan the Mac slept through for longer than this read out-of-date bars: it runs again
KEEP_JOBS = 30


class ScanError(ValueError):
    """Bad input (the route answers 400)."""


# ── coin size (crypto round 4, part C) ────────────────────────
def volume_ranks(uni: list[dict[str, Any]],
                 bars: dict[tuple[str, str], pd.DataFrame]) -> tuple[dict[str, int], int] | None:
    """({Binance perpetual: its place by the money traded over its last 30 closed daily bars, 1 = the most}, how many
    Binance perpetuals have no daily bars in this scan). None when Binance's list or every daily bar is missing. The
    tests ranked Binance coins only, so a coin listed only on Bybit has no rank."""
    names = [u["symbol"] for u in uni if u["symbol"].startswith("BINANCE:")]
    loaded = [x for x in names if bars.get((x, "1d")) is not None]
    if not loaded:
        return None
    vol = {x: float(df["volume"].tail(30).sum()) for x in loaded if len(df := bars[(x, "1d")]) >= 30}
    return {x: n for n, x in enumerate(sorted(vol, key=lambda x: (-vol[x], x)), 1)}, len(names) - len(loaded)


def size_test(groups: list[dict[str, Any]] | None, symbol: str,
              ranked: tuple[dict[str, int], int] | None) -> dict[str, Any] | None:
    """How the strategy did on coins of this size (its file's `coin_ranks`), or None when it was not tested by size.
    `result`: supported, failed, unknown (not proven, or a coin that could not be ranked), or unavailable: this scan
    cannot tell the coin's size. Every missing coin could rank above this one, so its group counts only when it would
    stay the same."""
    if not groups:
        return None
    if ranked is None:
        return {"rank": None, "result": "unavailable"}
    ranks, missing = ranked
    rank = ranks.get(symbol)
    if rank is None:
        return {"rank": None, "result": "unknown"}

    def group(r: int) -> int | None:
        return next((i for i, g in enumerate(groups) if g["to"] is None or r <= g["to"]), None)
    at = group(rank)
    if at != group(rank + missing):
        return {"rank": rank, "result": "unavailable"}
    if at is None:
        return {"rank": rank, "result": "unknown"}
    return {"rank": rank, "first": groups[at - 1]["to"] + 1 if at else 1, **groups[at]}


def tested_tickers(universe: str) -> set[str]:
    """The tickers of a batch universe (`universe: ndx100` in a strategy file): the only ones that strategy scans,
    because it was tested on no others. Raises on an unknown name: a typo must not let it scan every stock."""
    from lemma.backtest.batch import UNIVERSES, universe_rows
    if universe not in UNIVERSES:
        raise ScanError(f"unknown universe {universe!r} in a strategy file: use one of {', '.join(UNIVERSES)}")
    return {s.split(":")[1] for s, _ in universe_rows(universe)}


# ── strategies ───────────────────────────────────────────────
def strategies(market: str, kind: str, grades: list[dict[str, Any]] | None = None,
               retired: bool = False) -> list[dict[str, Any]]:
    """Live strategies of this market and kind with their backtest grade (None when untested). `retired`: instead the
    rejected ones graded D or better (or, when none is, all of them), the best-scoring version of each (for the
    watch-only list)."""
    from lemma.backtest import grade as gr
    from lemma.screener import hunt
    from lemma.strategies.spec import load_spec, trade_kind

    grades = gr.strategy_grades() if grades is None else grades
    out = []
    for s in hunt.strategies_for(market, grades, retired):
        raw = yaml.safe_load((ROOT / s["spec"]).read_text(encoding="utf-8")) or {}
        k = trade_kind(raw, s["tf"])
        if (k if k != "bagger" else "swing") != kind:
            continue
        g = s["grade_info"] or {}
        best = (g.get("results") or [{}])[0]
        job = str(best.get("id") or "")
        out.append({"spec": s["spec"], "name": s["name"], "tf": str(s["tf"]), "kind": k, "grade": g.get("grade"),
                    "score": g.get("score"), "parsed": load_spec(ROOT / s["spec"]), "coin_ranks": raw.get("coin_ranks"),
                    "universe": raw.get("universe"), "min_bars": raw.get("min_bars"),
                    "job": job if len(job) == 12 and all(c in "0123456789abcdef" for c in job) else None})
    if retired:
        best_of: dict[str, dict[str, Any]] = {}
        # none graded D or better (crypto intraday since round 6): the best of the rest, F included, still watch only
        # (Rassam, 2026-12-13: "Show it, labelled F")
        keep = [s for s in out if s["grade"] in tuple("ABCD")] or out
        for s in sorted(keep, key=lambda s: -(s["score"] or 0)):
            best_of.setdefault(re.sub(r"-v\d+$", "", Path(s["spec"]).stem), s)
        out = list(best_of.values())
    return sorted(out, key=lambda s: ("ABCDF".index(s["grade"]) if s["grade"] in tuple("ABCDF") else 9, s["name"]))


def _archived(market: str, kind: str) -> int:
    """How many different strategies of this market and kind are in the Tester's archive. Reads its index, because
    `editor.archive` also works out whether each can be restored (7 s for 80)."""
    from lemma.strategies import editor
    from lemma.strategies.spec import trade_kind
    found = set()
    for e in editor._index():
        try:
            raw = yaml.safe_load((editor.TRASH / e["file"]).read_text(encoding="utf-8")) or {}
            k = trade_kind(raw)
        except Exception:  # noqa: BLE001, S112 - a broken archived file must not stop the scan
            continue
        if raw.get("market") == market and (k if k != "bagger" else "swing") == kind:
            found.add(e["spec"])
    return len(found)


def empty_note(market: str, kind: str) -> str:
    """Why a market and kind has nothing to scan with, and how many live strategies the other kind has (Rassam,
    2026-11-28, on an empty crypto intraday tab: "fix this")."""
    from lemma.strategies.spec import trade_kind
    retired = 0
    for p in sorted((ROOT / "strategies").glob("*.yaml")):
        raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        k = trade_kind(raw)
        if raw.get("market") == market and (k if k != "bagger" else "swing") == kind and raw.get("status") == "rejected":
            retired += 1
    other = "swing" if kind == "intraday" else "intraday"
    n = len(strategies(market, other))
    why = (f"No {market.upper()} {kind} strategy is live: {retired} were tested and retired, none made money out of "
           "sample after fees and slippage" if retired else
           f"No {market.upper()} {kind} strategy is live: {gone} {'is' if gone == 1 else 'are'} in the Tester's archive"
           if (gone := _archived(market, kind)) else f"No {market.upper()} {kind} strategy has been built yet")
    return f"{why}. {other.title()} has {n} live {'strategy' if n == 1 else 'strategies'}."


def hold_text(spec: Any, market: str, tf: str) -> str | None:
    """The strategy's longest hold in days, from its time stop."""
    try:
        bars = int(float(spec.exit.get("time_stop_bars") or 0))
    except (TypeError, ValueError):
        return None
    if bars <= 0:
        return None
    if tf == "1d":
        return f"up to {bars} sessions" if market != "crypto" else f"up to {bars} days"
    per_day = 24 * 3600 / TF_SECONDS.get(tf, 3600) if market == "crypto" else 7 * 3600 / TF_SECONDS.get(tf, 3600)
    days = bars / per_day
    unit = "days" if market == "crypto" else "sessions"
    return f"up to {days:.1f} {unit}" if days < 3 else f"up to {days:.0f} {unit}"


def eta(trades: list[dict[str, Any]], rr: float | None, tf: str, market: str) -> dict[str, Any] | None:
    """How often and how fast the strategy's own batch trades reached this target's R (backtest/timing.py), in days
    for crypto (24/7 bars) and in sessions for stocks. None without timing data or a target."""
    from lemma.backtest.timing import days_to_target
    if not rr or not trades:
        return None
    if market != "crypto":
        est = days_to_target(trades, rr, tf)
        return est and est | {"unit": "sessions"}
    est = days_to_target(trades, rr, "1d")  # bar counts: timing.py turns hours into IDX sessions, crypto has none
    if not est:
        return None
    k = TF_SECONDS.get(tf, 86_400) / 86_400
    return est | {f: None if est[f] is None else round(est[f] * k, 1) for f in ("median_days", "p25_days", "p75_days")} \
        | {"unit": "days"}


def evaluate(spec: Any, df: pd.DataFrame, sides: tuple[str, ...], min_share: float = MIN_SHARE) -> list[dict[str, Any]]:
    """For each side the strategy trades: the share of its conditions (entry rules + confluences) that hold on the last
    bar, what is missing, whether the full entry fired, and the plan from its own stop and target. Only sides with
    at least `min_share` of their conditions met and a usable stop are returned."""
    from lemma.screener.hunt import idx_tick
    from lemma.strategies.spec import build_signals, manage_text, target_distance
    from lemma.ta import indicators as ind

    man = spec.exit.get("manage") or {}
    stp = (spec.raw.get("entry") or {}).get("stop")
    sig = build_signals(spec, df)
    close = float(sig["close"].iloc[-1])
    atr = float(ind.atr(df, 14).iloc[-1])
    out = []
    for side in sides:
        rules_def = getattr(spec, side)
        if rules_def is None:
            continue
        conds = [(r, bool(sig[f"{side}_rule::{k}"].iloc[-1])) for k, r in enumerate(rules_def.rules)]
        conds += [(c["name"], bool(sig[f"{side}_conf::{c['name']}"].iloc[-1])) for c in rules_def.confluences]
        if not conds:
            continue
        met = sum(ok for _, ok in conds)
        share = met / len(conds)
        dist = float(sig["stop_dist" if side == "long" else "stop_dist_short"].iloc[-1])
        if share < min_share or not (math.isfinite(dist) and dist > 0 and close > 0) or (side == "long" and dist >= close):
            continue
        sgn = 1 if side == "long" else -1
        tdist = target_distance(spec.exit.get("target", {}), dist, close, atr if math.isfinite(atr) else None)
        own = math.isfinite(tdist) and tdist > 0
        entry = close
        if stp:  # entry.stop: the backtest's order, one tick past the last bar's high (low for a short), with the
            # signal's stop and target distances kept from there (engine.py; IDX ticks, other markets the price itself)
            edge = float(df["high" if side == "long" else "low"].iloc[-1])
            entry = edge + sgn * (idx_tick(edge) if spec.market == "idx" else 0.0)
        out.append({
            "side": side, "fired": bool(sig[f"{side}_entry"].iloc[-1]), "share": round(share, 3), "met": met,
            "total": len(conds), "missing": [name for name, ok in conds if not ok],
            "plan": {"entry": entry, "stop": entry - sgn * dist, "targets": [entry + sgn * (tdist if own else 2 * dist)],
                     # `targets` stays the final target only: the paper order's take-profit is its first entry
                     "tps": [{"r": float(x["at_r"]), "pct": float(x["pct"]), "price": entry + sgn * float(x["at_r"]) * dist}
                             for x in sorted(man.get("partials") or [], key=lambda x: float(x["at_r"]))],
                     "manage": manage_text(man, entry, dist, lambda v: f"{v:.6g}", side),
                     # a buy stop, not a market entry: how many sessions it lives, and the bar it was read on
                     "entry_stop": {"within_bars": int(stp["within_bars"]), "bar_time": int(df.index[-1].timestamp())} if stp else None,
                     "target_note": None if own else "the strategy trails its exit; 2R shown for reference",
                     "atr_pct": 100 * atr / close if math.isfinite(atr) else None},
        })
    return out


def _ends(df: pd.DataFrame, tf: str) -> float:
    """When a limit plan read on the last closed bar runs out: limits.VALID_BARS bars after that bar closed."""
    return df.index[-1].timestamp() + (1 + limits.VALID_BARS) * TF_SECONDS.get(tf, 86_400)


def _bench(bars: dict[tuple[str, str], pd.DataFrame], tf: str) -> float | None:
    """The 20-bar return to compare with on `tf`: Bitcoin's own (ETHBTCUSDT.P only ends like it), else the median."""
    rets = {s.split(":")[-1].removesuffix(".P"): float(d["close"].iloc[-1] / d["close"].iloc[-21] - 1)
            for (s, t), d in bars.items() if t == tf and len(d) > 21}
    return rets["BTCUSDT"] if "BTCUSDT" in rets else float(np.median(list(rets.values()))) if rets else None


def coin_plans(uni: list[dict[str, Any]], bars: dict[tuple[str, str], pd.DataFrame], kind: str, cfg: dict[str, Any],
               pumped: dict[str, str], errors: list[str], progress: Any = None) -> tuple[list[dict[str, Any]], str]:
    """A long and a short limit plan for every coin (None where no level is in reach), and a one-line count."""
    from lemma.screener import hunt
    tf = limits.PLAN_TF[kind]
    bench = _bench(bars, tf)
    out: list[dict[str, Any]] = []
    for n, u in enumerate(uni):
        if progress and n % 25 == 0:
            progress(n, len(uni), "limit plans")
        df = bars.get((u["symbol"], tf))
        if df is None or len(df) < 60:
            continue
        extra = {"value_traded": u["value"], "market": "crypto", "pump": u["symbol"] in pumped}
        try:
            sides = {side: limits.for_coin(u["symbol"], df, side, kind, _ends(df, tf), hunt.confirmations(df, side, cfg, bench)["flags"], extra)
                     for side in ("long", "short")}
        except Exception as e:  # noqa: BLE001 - one coin must not stop the rest
            if len(errors) < 40:
                errors.append(f"{u['symbol']} limit plan: {type(e).__name__}: {str(e)[:90]}")
            continue
        out.append({"symbol": u["symbol"], "name": u["name"], "venues": u.get("venues"), "tf": tf,
                    "price": float(df["close"].iloc[-1]), "bar_time": int(df.index[-1].timestamp()),
                    "value_traded": u["value"], "pump": u["symbol"] in pumped, **sides})
    longs, shorts = (sum(1 for c in out if c[s]) for s in ("long", "short"))
    none = sum(1 for c in out if not c["long"] and not c["short"])
    note = f"{longs} long and {shorts} short limit plans on {tf} candles, from {len(out)} of {len(uni)} coins."
    if none:
        note += f" {none} {'has' if none == 1 else 'have'} no usable level in reach."
    if len(out) < len(uni):
        note += f" {len(uni) - len(out)} could not be planned: under 60 candles, or their candles could not be read."
    return out, note


def rank(rows: list[dict[str, Any]], all_fired: bool = False) -> list[dict[str, Any]]:
    """Best trade first: trade grade, then fired before near-misses, then score; at most PER_SYMBOL rows a symbol.
    `all_fired`: rows whose entry fired are kept past MAX_ROWS too, after the others (IDX: the bot takes every one)."""
    rows = sorted(rows, key=lambda r: ("ABCDF".index(r["grade"]), not r["fired"], -r["score"], -r["share"]))
    seen: dict[str, int] = {}
    out = []
    for r in rows:
        if seen.get(r["symbol"], 0) < PER_SYMBOL:
            seen[r["symbol"]] = seen.get(r["symbol"], 0) + 1
            out.append(r)
    return out[:MAX_ROWS] + ([r for r in out[MAX_ROWS:] if r["fired"]] if all_fired else [])


# ── bars ─────────────────────────────────────────────────────
def _http(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "lemma/0.1"})
    with binance_budget.bulk(), binance_budget.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def _closed(df: pd.DataFrame, tf: str, now: float) -> pd.DataFrame:
    if df.empty:
        return df
    return df.iloc[:-1] if df.index[-1].timestamp() + TF_SECONDS.get(tf, 86_400) > now else df


def crypto_bars(venue: str, ticker: str, tf: str, now: float) -> pd.DataFrame:
    """Closed futures candles from the venue's public REST (perpetuals: what Rassam trades)."""
    ticker = urllib.parse.quote(ticker)  # some new listings have non-ASCII tickers
    if venue == "binance":
        rows = _http(f"https://fapi.binance.com/fapi/v1/klines?symbol={ticker}&interval={tf}&limit={BARS}")
        # quote volume (comparable across coins) and the share of it bought at market, for taker()
        k = [(r[0], r[1], r[2], r[3], r[4], r[7], float(r[10]) / float(r[7]) if float(r[7]) else math.nan) for r in rows]
    else:
        url = f"https://api.bybit.com/v5/market/kline?category=linear&symbol={ticker}&interval={BYBIT_TF[tf]}&limit={BARS}"
        from lemma.screener.crypto import bybit_wait
        for wait in (0.5, 1.5, 3.0, None):  # Bybit answers a burst with an error body (retCode 10006), not candles
            bybit_wait()
            res = _http(url)
            if isinstance(res.get("result"), dict) and "list" in res["result"]:
                break
            if wait is None:
                raise RuntimeError(f"Bybit refused the candles: {res.get('retMsg') or res.get('retCode')}")
            time.sleep(wait)
        k = [(r[0], r[1], r[2], r[3], r[4], r[6]) for r in reversed(res["result"]["list"])]  # newest first
    cols = ["t", "open", "high", "low", "close", "volume", *(["taker"] if venue == "binance" else [])]  # Bybit has no taker data
    df = pd.DataFrame(k, columns=cols).astype(float)
    df.index = pd.to_datetime(df.pop("t").astype("int64"), unit="ms", utc=True)
    return _closed(df, tf, now)


def _universe(market: str, kind: str, venue: str, tfs: list[str], now: float, errors: list[str],
              progress: Any = None) -> tuple[list[dict[str, Any]], dict[tuple[str, str], pd.DataFrame], str]:
    """[{symbol, name, value}], {(symbol, tf): bars}, a one-line description of what was scanned."""
    bars: dict[tuple[str, str], pd.DataFrame] = {}
    if market == "crypto":
        from lemma.screener import crypto
        coins, listed, down = crypto.listing(venue)
        uni = [{"symbol": r["symbol"], "name": r["ticker"], "value": r["vol_1d"], "ticker": r["ticker"],
                "venue": r["symbol"].split(":")[0].lower(), "venues": r["venues"]}
               for r in coins if (r.get("vol_1d") or 0) > 0]  # every coin trading today; each row shows its value traded
        jobs = [(u, tf) for u in uni for tf in tfs]
        stop: dict[str, str] = {}  # venue -> why its requests ended; the other venue goes on
        failed: dict[tuple[str, str], str] = {}
        tally, said = {"n": 0}, threading.Lock()  # loading can take minutes when the venue is busy: say how far it got

        def one(job: tuple[dict[str, Any], str]) -> None:
            u, tf = job
            v = u["venue"]
            if v in stop:
                return
            try:
                df = crypto_bars(v, u["ticker"], tf, now)
                df.attrs["symbol"] = u["symbol"]
                bars[(u["symbol"], tf)] = df
                failed.pop((u["symbol"], tf), None)
            except binance_budget.Busy as e:
                stop[v] = f"{e}; the scan is partial"
            except urllib.error.HTTPError as e:
                if e.code in (403, 418, 429):  # rate limited (Bybit's is 403, "wait 10 minutes"): stop, report what we have
                    stop[v] = f"{v.title()} limited the requests (HTTP {e.code}); the scan is partial"
                else:
                    failed[(u["symbol"], tf)] = f"{u['symbol']} {tf}: HTTP {e.code}"
            except Exception as e:  # noqa: BLE001 - one coin must not stop the scan
                failed[(u["symbol"], tf)] = f"{u['symbol']} {tf}: {type(e).__name__}: {str(e)[:80]}"
            time.sleep(0.15)  # ~25 requests a second over 4 threads: under the venue limits
            if progress:
                with said:
                    tally["n"] += 1
                    if tally["n"] % 25 == 0:
                        progress(min(tally["n"] // len(tfs), len(uni)), len(uni), "loading bars")  # in coins, as the popup says

        with ThreadPoolExecutor(4) as ex:
            list(ex.map(one, jobs))
            # a second try for the coins that failed: the app's own table shares the venue's limit with this scan
            list(ex.map(one, [(u, tf) for u, tf in jobs if (u["symbol"], tf) in failed]))
        errors.extend(failed.values())
        errors[:0] = [*(f"{v.title()}'s coin list could not be read ({e}); the scan is partial" for v, e in down.items()),
                      *stop.values()]
        if venue == "all":
            what = (f"every coin USDT perpetual on Binance and Bybit that traded today: {len(uni)} coins ("
                    + ", ".join(f"{n} on {v.title()}" for v, n in listed.items())
                    + f", {sum(len(u['venues']) > 1 for u in uni)} of them on both)")
        else:
            what = f"every {venue.title()} coin USDT perpetual that traded today ({len(uni)})"
        new = sum(any((d := bars.get((u["symbol"], tf))) is not None and len(d) < 60 for tf in tfs) for u in uni)
        if new:
            what += f"; {new} are too new for some timeframes (under 60 bars)"
        lost = sum(any((u["symbol"], tf) not in bars for tf in tfs) for u in uni)
        return uni, bars, f"{what}, except {lost} whose candles could not be read" if lost else what

    if market == "idx":
        from lemma.brief import build, picks
        ctx = build.Context.load()
        i = ctx.row(ctx.last_date())
        traded = (ctx.p["raw_volume"].iloc[max(0, i - IDX_TRADED + 1):i + 1].fillna(0) > 0).any()
        value = ctx.f["value20"].iloc[i].reindex(traded.index).fillna(0)[traded].sort_values(ascending=False)
        uni = [{"symbol": f"IDX:{t}", "name": ctx.names.get(t, ""), "value": float(v)} for t, v in value.items()]
        for u in uni:  # intraday too: _pump_flags reads daily bars
            bars[(u["symbol"], "1d")] = picks._frame(ctx, i, u["symbol"][4:], "1d")
        every = f"every IDX stock that traded in the last {IDX_TRADED} sessions ({len(uni)})"
        if kind == "swing":
            return uni, bars, f"{every}, daily bars to {ctx.dates[i].date()}"
        _stock_hourly(uni, tfs, now, bars, errors)
        return uni, bars, f"{every}, on hourly bars"

    from lemma.backtest.batch import universe_rows
    from lemma.screener import stocks
    # the Nasdaq strategies were tested on the Nasdaq-100, and about 15 of its stocks are not in the S&P 500
    names = ({s.split(":")[1]: n for s, n in universe_rows("ndx100")}
             | {u["ticker"]: u["name"] for u in stocks.universe("us")})
    daily = _us_daily(list(names), errors)
    value = {t: float((d["close"] * d["volume"]).tail(20).mean()) for t, d in daily.items() if len(d) >= 30}
    order = sorted(value, key=lambda t: -value[t])
    if kind == "intraday":
        order = order[:US_INTRADAY_TOP]
    uni = [{"symbol": f"US:{t}", "name": names.get(t, ""), "value": value[t]} for t in order]
    if kind == "swing":
        for u in uni:
            df = _closed_daily(daily[u["symbol"][3:]], now)
            df.attrs["symbol"] = u["symbol"]
            bars[(u["symbol"], "1d")] = df
        return uni, bars, "the S&P 500, the Nasdaq-100 and your US watchlist on daily bars"
    _stock_hourly(uni, tfs, now, bars, errors)
    return uni, bars, f"the {len(uni)} most traded US stocks on hourly bars"


def _closed_daily(df: pd.DataFrame, now: float) -> pd.DataFrame:
    from lemma.backtest.batch import closed_bars
    return closed_bars(df, "1d", pd.Timestamp(now, unit="s", tz="UTC"), market="us") if len(df) else df


def _us_daily(tickers: list[str], errors: list[str]) -> dict[str, pd.DataFrame]:
    import logging

    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    yf_of = {t: t.replace(".", "-") for t in tickers}
    raw = yf.download(list(yf_of.values()), period="2y", interval="1d", group_by="ticker", auto_adjust=True,
                      progress=False, threads=True)
    out = {}
    for t, y in yf_of.items():
        try:
            d = raw[y].rename(columns=str.lower)[["open", "high", "low", "close", "volume"]].dropna(subset=["close"])
        except KeyError:
            continue
        if len(d):
            d.index = pd.DatetimeIndex(d.index).tz_localize("UTC") if d.index.tz is None else d.index.tz_convert("UTC")
            out[t] = d
    if len(out) < len(tickers) // 2:
        errors.append(f"Yahoo returned daily bars for only {len(out)} of {len(tickers)} US stocks")
    return out


def _stock_hourly(uni: list[dict[str, Any]], tfs: list[str], now: float,
                  bars: dict[tuple[str, str], pd.DataFrame], errors: list[str]) -> None:
    """Hourly stock bars the way the batch builds them (load_ohlcv, session-anchored), the last 90 days."""
    from lemma.backtest.batch import closed_bars
    from lemma.data.market import load_ohlcv
    start = (datetime.fromtimestamp(now, UTC) - timedelta(days=90)).strftime("%Y-%m-%d")

    def one(job: tuple[dict[str, Any], str]) -> None:
        u, tf = job
        try:
            m = "idx" if u["symbol"].startswith("IDX:") else "us"
            at = pd.Timestamp(now, unit="s", tz="UTC")
            df = closed_bars(load_ohlcv(u["symbol"], tf, start), tf, at, market=m)
            df = df[df.index + pd.Timedelta(seconds=TF_SECONDS[tf]) <= at]  # a past `now` (an older Brief) sees no later bar
            df.attrs["symbol"] = u["symbol"]
            bars[(u["symbol"], tf)] = df
        except Exception as e:  # noqa: BLE001
            errors.append(f"{u['symbol']} {tf}: {type(e).__name__}: {str(e)[:80]}")

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, [(u, tf) for u in uni for tf in tfs]))


# ── the scan ─────────────────────────────────────────────────
def _pump_flags(market: str, venue: str, uni: list[dict[str, Any]],
                bars: dict[tuple[str, str], pd.DataFrame]) -> dict[str, str]:
    """{symbol: why} for symbols the pump rules flag now (IDX: the batch filter's pump rule on daily bars; crypto: the
    movers scan's extended or dumping stage when it exists)."""
    from lemma.backtest import pumps
    out: dict[str, str] = {}
    if market == "crypto" and hasattr(pumps, "crypto_movers"):
        try:
            perp = {u["symbol"].removesuffix(".P"): u["symbol"] for u in uni}  # movers name the pair, the table the perp
            for r in pumps.crypto_movers(venue, top=100).get("rows", []):
                if r.get("stage") in ("extended", "dumping"):
                    key = str(r["symbol"]).removesuffix(".P")
                    out[perp.get(key, key)] = f"pump stage: {r['stage']}"
        except Exception:  # noqa: BLE001, S110 - the flag is optional: no movers scan, no pump flags
            pass
    elif market == "idx":
        from lemma.strategies.expr import Evaluator
        rule = pumps.pump_expr(pumps.config("idx"), 1) if pumps.config("idx").get("pump") else None
        for u in uni if rule else []:
            df = bars.get((u["symbol"], "1d"))
            if df is not None and len(df) > 60:
                try:
                    if bool(Evaluator(df).eval_bool(rule).iloc[-1]):
                        out[u["symbol"]] = "pump rule: doubled off its low or limit-like up days"
                except Exception:  # noqa: BLE001, S110 - a stock too short for the rule is simply not flagged
                    pass
    return out


def scan(market: str, kind: str, venue: str = "all", progress: Any = None, now: float | None = None) -> dict[str, Any]:
    if market not in MARKETS or kind not in KINDS or venue not in VENUES:
        raise ScanError(f"market must be one of {MARKETS}, kind one of {KINDS}, venue one of {VENUES}")
    from lemma.screener import hunt
    now = now or time.time()
    errors: list[str] = []
    strats = strategies(market, kind)
    share_min = CRYPTO_MIN_SHARE if market == "crypto" else MIN_SHARE
    # Crypto screens every coin (Rassam, 2026-11-29) and must not come back empty (2026-12-13: "i dont want the
    # screener to filter so much coins that it doesnt detect any at all"): the best retired strategies always run
    # beside the live ones, whose event rules (new listings, delisting notices) fire only a few days a month. Their
    # rows are watch only: capped at D, never an alert, never taken by the bot.
    watch = [s | {"watch": True} for s in strategies(market, kind, retired=True)] if market == "crypto" else []
    watch_only = bool(watch) and not strats
    strats = strats + watch
    base = {"watch_only": watch_only, "watch_why": f"{empty_note(market, kind)} {WATCH_EVIDENCE[kind]}" if watch_only else None, "market": market, "kind": kind, "venue": venue if market == "crypto" else None,
            "as_of": datetime.fromtimestamp(now, UTC).isoformat(timespec="seconds"), "min_share": share_min,
            "strategies": [{k: s[k] for k in ("spec", "name", "tf", "grade")} | {"watch": bool(s.get("watch"))} for s in strats]}
    if not strats and market != "crypto":  # crypto still makes its limit plans for every coin
        return base | {"rows": [], "scanned": 0, "universe": 0, "what": "", "errors": [], "note": empty_note(market, kind)}
    tfs = sorted({s["tf"] for s in strats} | ({limits.PLAN_TF[kind]} if market == "crypto" else set()))
    if progress:
        progress(0, 0, "loading bars")
    uni, bars, what = _universe(market, kind, venue, tfs, now, errors, progress)
    sides = ("long",) if market == "idx" else ("long", "short")  # IDX retail cannot short
    cfg = hunt.config()
    liquid = {u["symbol"] for u in uni if u["value"] >= IDX_LIQUID} if market == "idx" else None
    bench = {tf: _bench({k: d for k, d in bars.items() if liquid is None or k[0] in liquid}, tf) for tf in tfs}
    newest = {tf: max((d.index[-1] for (_, t), d in bars.items() if t == tf and d is not None and len(d)), default=None)
              for tf in tfs} if market == "idx" else {}
    quiet: set[str] = set()  # IDX stocks with no trade on their last bar
    ranked = volume_ranks(uni, bars) if market == "crypto" else None
    only: dict[str, set[str]] = {}
    for s in strats:
        if s.get("universe"):
            try:
                only[s["spec"]] = tested_tickers(s["universe"])
            except Exception as e:  # noqa: BLE001 - this strategy scans nothing and says why; the others go on
                only[s["spec"]] = set()
                errors.append(f"{s['name']}: {str(e)[:150]}")
    pumped = _pump_flags(market, venue, uni, bars)
    from lemma.backtest import batch
    from lemma.backtest.timing import backed_level
    jobs = {s["spec"]: ((batch.get_trades(s["job"]) or {}).get("trades") or []) if s["job"] else [] for s in strats}
    backed = {spec: backed_level(tr) for spec, tr in jobs.items()} if market == "crypto" else {}
    # crypto: a stop wider than the widest its strategy's backtest took is outside what was tested (D-194)
    widest = {spec: max((abs(x["entry"] - x["stop"]) / x["entry"] for x in tr if x.get("stop") and x.get("entry")), default=None)
              for spec, tr in jobs.items()} if market == "crypto" else {}
    rows: list[dict[str, Any]] = []
    for n, u in enumerate(uni):
        if progress and n % 10 == 0:
            progress(n, len(uni), "checking strategies")
        for s in strats:
            df = bars.get((u["symbol"], s["tf"]))
            # min_bars: a strategy on young coins (listing age) says how few bars it can read; 60 otherwise
            if df is None or len(df) < (s.get("min_bars") or 60) or (s["spec"] in only and u["symbol"].split(":")[-1] not in only[s["spec"]]):
                continue
            # daily: the panel's flat filler bar; hourly: no volume test, Yahoo's 09:00 bar always reads 0
            if market == "idx" and (df["volume"].iloc[-1] <= 0 if s["tf"] == "1d" else df.index[-1] < newest[s["tf"]]):
                quiet.add(u["symbol"])
                continue
            df.attrs["ppy"] = 242 if market == "idx" and s["tf"] == "1d" else 365 * 86_400 / TF_SECONDS.get(s["tf"], 86_400)
            try:
                found = evaluate(s["parsed"], df, sides, share_min)
            except Exception as e:  # noqa: BLE001 - one strategy that cannot run on one symbol is reported, not fatal
                if len(errors) < 40:
                    errors.append(f"{u['symbol']} {s['name']}: {type(e).__name__}: {str(e)[:90]}")
                continue
            for c in found:
                if s["spec"] in EVENT_RULES and not c["fired"]:
                    continue
                far = widest.get(s["spec"])
                if far is not None and abs(c["plan"]["entry"] - c["plan"]["stop"]) / c["plan"]["entry"] > far + 1e-9:
                    continue
                try:
                    conf = hunt.confirmations(df, c["side"], cfg, bench[s["tf"]])
                except Exception:  # noqa: BLE001 - too few bars for a chart check: no chart points
                    conf = {"flags": {}}
                plan = {**c["plan"], "value_traded": u["value"], "market": market, "pump": u["symbol"] in pumped}
                g = tradegrade.grade_trade(plan, s["grade"], c["share"], conf["flags"])
                if market == "crypto":
                    verdict, why = tradegrade.crypto_rr(g["rr"], kind, c["fired"], bool(plan.get("target_note")),
                                                        backed[s["spec"]])
                    if verdict == "drop":
                        continue
                    if verdict == "avoid" and "ABCDF".index(g["grade"]) < 3:
                        g["grade"] = "D"
                    if why:
                        g["why"].append(why)
                if s.get("watch") and "ABCDF".index(g["grade"]) < 3:
                    g["grade"] = "D"
                    g["why"].append("capped at D: its strategy failed testing and was retired, so watch only")
                size = size_test(s.get("coin_ranks"), u["symbol"], ranked) if market == "crypto" else None
                if size and size["result"] == "failed":
                    if "ABCDF".index(g["grade"]) < 3:
                        g["grade"] = "D"
                    g["why"].append(f"capped at D: on coins of this size (volume rank {size['rank']}) its {size['trades']} trades "
                                    f"averaged {size['avg_r']:+.2f}R in the {size['period']} test")
                if market == "crypto":
                    try:
                        plan["limit"] = limits.beside(u["symbol"], df, c["side"], plan, _ends(df, s["tf"]), s["name"],
                                                      bool(s.get("watch")))
                    except Exception as e:  # noqa: BLE001 - the setup stands without its limit plan
                        plan["limit"] = None
                        if len(errors) < 40:
                            errors.append(f"{u['symbol']} limit plan: {type(e).__name__}: {str(e)[:90]}")
                rows.append({"symbol": u["symbol"], "name": u["name"], "venues": u.get("venues"),
                             "watch_only": bool(s.get("watch")), "size_test": size, "side": c["side"], "strategy": s["name"],
                             "spec": s["spec"], "strategy_grade": s["grade"], "tf": s["tf"], "fired": c["fired"],
                             "share": c["share"], "met": c["met"], "total": c["total"], "missing": c["missing"],
                             "plan": plan, "hold": hold_text(s["parsed"], market, s["tf"]), "flags": conf["flags"],
                             "pump": pumped.get(u["symbol"]), "bar_time": int(df.index[-1].timestamp()),
                             "eta": eta(jobs[s["spec"]], g["rr"], s["tf"], market),
                             "grade": g["grade"], "score": g["score"], "risk": g["risk"], "rr": g["rr"], "why": g["why"]})
    coins, coins_note = coin_plans(uni, bars, kind, cfg, pumped, errors, progress) if market == "crypto" else (None, None)
    if progress:
        progress(len(uni), len(uni), "ranking")
    ranked = rank(rows, all_fired=market == "idx")
    if market == "idx" and kind == "swing":
        ranked, stock_order = idx_order.tag(ranked)
    if market == "crypto":
        ranked, coin_order = coin_rank.tag(ranked, coins, now)
    scanned = len({s for s, t in bars if t in tfs})  # not the daily bars loaded only for the IDX pump rule
    if quiet:
        what += f"; {len(quiet)} skipped: no trade on their last bar"
    base |= {"coins": coins, "coins_note": coins_note} | ({"coin_order": coin_order} if market == "crypto" else {})
    if market == "idx" and kind == "swing":
        base["stock_order"] = stock_order
    if not strats:
        return base | {"rows": [], "matches": 0, "scanned": scanned, "universe": len(uni), "what": what,
                       "errors": errors[:40], "note": empty_note(market, kind)}
    return base | {"rows": ranked, "matches": len(rows), "scanned": scanned, "universe": len(uni),
                   "what": what, "errors": errors[:40],
                   "note": (f"Watch only, no tested edge: no crypto {kind} strategy is live, so {scanned} of {len(uni)} coins were "
                            f"checked against the {len(strats)} best retired ones. " if watch_only else
                            f"{len(watch)} retired {'strategy runs' if len(watch) == 1 else 'strategies run'} beside the live ones, "
                            "watch only (capped at D, no alerts). "
                            if watch else "") +
                           (f"{len(rows)} setups meet at least {share_min:.0%} of a strategy's conditions"
                            f"{'' if len(rows) <= len(ranked) else f'; the best {len(ranked)} are shown'}."
                            if rows else f"No symbol meets {share_min:.0%} of any {kind} strategy's conditions now.")}


# ── jobs (own process) ───────────────────────────────────────
def _path(job_id: str) -> Path:
    if not (len(job_id) == 12 and all(c in "0123456789abcdef" for c in job_id)):
        raise ScanError("bad job id")
    return JOBS / f"{job_id}.json"


def _write(job: dict[str, Any]) -> None:
    JOBS.mkdir(parents=True, exist_ok=True)
    tmp = _path(job["job_id"]).with_suffix(".tmp")
    # beat: awake time, the same clock in every process since boot; time.monotonic (mach_absolute_time) stops while the Mac sleeps
    tmp.write_text(json.dumps(sanitize(job | {"beat": time.monotonic()}), ensure_ascii=False), encoding="utf-8")
    tmp.replace(_path(job["job_id"]))


_PROCS: dict[str, subprocess.Popen[bytes]] = {}  # the scans this process started; poll() works on Windows too


def get(job_id: str) -> dict[str, Any] | None:
    proc = _PROCS.get(job_id)
    gone = proc is not None and proc.poll() is not None  # asked before the file is read: a scan writes its result, then ends
    try:
        job = json.loads(_path(job_id).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if job["status"] in ("queued", "running"):
        # a scan frozen while the Mac sleeps is not stopped; after a reboot the beat is ahead (negative) or ages out
        idle = time.monotonic() - job["beat"] if "beat" in job else time.time() - job.get("updated", job["started"])
        if gone or not 0 <= idle <= STALE_RUN:
            job |= {"status": "error", "error": "The scan stopped without finishing. Run it again."}
    return job


def latest(market: str, kind: str, venue: str | None = None) -> dict[str, Any] | None:
    """The newest job for this market and kind (and venue for crypto), finished or not."""
    if not JOBS.exists():
        return None
    for p in sorted(JOBS.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        job = get(p.stem)
        if job and job["market"] == market and job["kind"] == kind and (market != "crypto" or job.get("venue") == venue):
            return job
    return None


def other_running(market: str, kind: str) -> bool:
    """A scan of this market's other kind is running: two at once on the crypto exchanges hit their request limits."""
    jobs = (latest(market, k, "all" if market == "crypto" else None) for k in KINDS if k != kind)
    return any(j and j["status"] in ("queued", "running") for j in jobs)


def start(market: str, kind: str, venue: str = "all", detach: bool = True) -> str:
    """Start a scan in its own process (or inline when `detach` is False, for tests). A scan of the same market, kind
    and venue already running is reused instead of starting a second one."""
    if market not in MARKETS or kind not in KINDS or venue not in VENUES:
        raise ScanError(f"market must be one of {', '.join(MARKETS)}, kind one of {', '.join(KINDS)}, "
                        f"venue one of {', '.join(VENUES)}.")
    v = venue if market == "crypto" else None
    run = latest(market, kind, v)
    if run and run["status"] in ("queued", "running"):
        return run["job_id"]
    job_id = uuid.uuid4().hex[:12]
    _write({"job_id": job_id, "market": market, "kind": kind, "venue": v, "status": "queued",
            "started": time.time(), "updated": time.time(), "progress": {"done": 0, "total": 0, "stage": "starting"}})
    for old in sorted(JOBS.glob("*.json"), key=lambda p: p.stat().st_mtime)[:-KEEP_JOBS]:
        old.unlink(missing_ok=True)
        _PROCS.pop(old.stem, None)
    if detach:
        log = (JOBS / f"{job_id}.log").open("w", encoding="utf-8")
        _PROCS[job_id] = subprocess.Popen([sys.executable, "-m", "lemma.screener.scan", job_id], cwd=ROOT, stdout=log,
                                          stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ})
    else:
        _run(job_id)
    return job_id


def _run(job_id: str) -> None:
    job = get(job_id) or {}
    last = {"t": 0.0}

    def progress(done: int, total: int, stage: str) -> None:
        if time.time() - last["t"] >= 1.5 or done == total:
            last["t"] = time.time()
            _write(job | {"status": "running", "updated": time.time(),
                          "progress": {"done": done, "total": total, "stage": stage}})

    try:
        for again in (True, False):  # bars read before a sleep are hours old by the end: scan once more, fresh
            wall, awake = time.time(), time.monotonic()
            out = scan(job["market"], job["kind"], job.get("venue") or "all", progress)
            slept = time.time() - wall - (time.monotonic() - awake)
            if slept <= SLEPT:
                break
            if not again:
                raise ScanError(f"The Mac slept {slept / 60:.0f} minutes into this scan and the one before it, so their "
                                "bars were out of date. Run it again.")
        _write(job | {"status": "done", "updated": time.time(), "finished": time.time(), "result": out,
                      "progress": {"done": out["universe"], "total": out["universe"], "stage": "done"}})
    except Exception as e:  # noqa: BLE001 - the job file carries the reason to the screen
        _write(job | {"status": "error", "updated": time.time(), "error": f"{type(e).__name__}: {str(e)[:300]}"})
        return
    try:  # the popup's Today view: every finished scan of the day and what it matched (screener/today.py)
        from lemma.screener import today
        today.record(job, out)
    except Exception as e:  # noqa: BLE001 - a log that cannot be written must not turn a finished scan into an error
        print(f"today log not written: {type(e).__name__}: {e}", file=sys.stderr)  # lands in the job's .log file


def compact(out: dict[str, Any], limit: int = 20) -> dict[str, Any]:
    """The scan for a bot or a shell: the best `limit` rows with the fields a trade call needs."""
    keep = ("symbol", "side", "strategy", "strategy_grade", "tf", "fired", "met", "total", "missing", "grade", "risk",
            "rr", "hold", "pump", "venues", "watch_only", "size_test")
    rows = [{k: r[k] for k in keep} | {k: r["plan"].get(k) for k in ("entry", "stop", "targets", "tps", "manage", "limit")}
            for r in out["rows"][:limit]]
    return {k: out.get(k) for k in ("market", "kind", "venue", "as_of", "what", "note", "scanned")} | {"rows": rows}


if __name__ == "__main__":
    # `python -m lemma.screener.scan <job_id>`: a job started by start(); or, for bots and the shell,
    # `python -m lemma.screener.scan <idx|us|crypto> <intraday|swing> [all|binance|bybit]`: scan now, print JSON
    if len(sys.argv) >= 3 and sys.argv[1] in MARKETS:
        print(json.dumps(sanitize(compact(scan(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "all"))),
                         ensure_ascii=False, indent=1))
    else:
        _run(sys.argv[1])
