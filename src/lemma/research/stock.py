"""Stock analysis for one IDX stock: the Brief's "Stock analysis" tab (GET /api/stock/analysis).

    build(symbol)     everything the tab shows, as one JSON-safe dict
    write / saved     data/cache/stock/IDX-<TICKER>.json

Built by code from free data, no AI. The layout follows three references Rassam gave on 2026-11-25: an IPOT stock
page (which panels a stock has), Blockworks' deep-research report (verdict and key insights first, scenarios, what to
monitor, sources) and Fortis' trading page (structure, flow, buy area, targets, stop on a close). Sections:

    summary       verdict first: bias, score, what is wrong, what to do, what to watch
    snapshot      the last session from the exchange's own daily summary, price limits, market value
    performance   change, low and high per period, with dates
    foreign       foreign buy / sell / net per session and per period, foreign share of turnover
    setups        which Lemma strategies fired on the last closed bar, with their grades
    concepts      every idea in the concept library read on the last closed bar, beside what was measured for it on IDX
    pack          the research pack (levels, cost distribution, flow estimate, evidence matrix, scenarios)
    company, ownership, financials, actions   from the exchange's public pages (see idx_company.py)
    unavailable   every panel of the reference app that has no free source, and why

Every figure is the exchange's or arithmetic on it. A section that cannot be built is None and named in `unavailable`
or `errors`; nothing is filled in with a guess. Paper only: nothing here places an order.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.brief import build as brief
from lemma.brief import data as bdata
from lemma.brief import picks, signals
from lemma.core import mapped
from lemma.core.jsonsafe import sanitize
from lemma.data.market import ROOT, DataError
from lemma.data.snapshot import active_auto_rejection

OUT = ROOT / "data" / "cache" / "stock"
OFFSETS = {"1W": pd.DateOffset(weeks=1), "1M": pd.DateOffset(months=1), "3M": pd.DateOffset(months=3),
           "6M": pd.DateOffset(months=6), "1Y": pd.DateOffset(years=1), "3Y": pd.DateOffset(years=3),
           "5Y": pd.DateOffset(years=5)}
PERIODS = ("1W", "1M", "3M", "6M", "YTD", "1Y", "3Y", "5Y")
FLOW_PERIODS = ("1D", "1W", "1M", "3M", "6M", "YTD", "1Y")
FLAT_PCT = 1.0  # a period's foreign net under this % of its gross flow is inside the estimate's error
_ctx: tuple[str, brief.Context] | None = None
_lock = threading.Lock()

# Panels of the reference broker app with no free source (checked 2026-11-25; Decision Log D-051). Each row is shown
# in the tab as "not available" with this reason, so a missing panel is never mistaken for a quiet one.
UNAVAILABLE = [
    {"panel": "Order book (bid/offer ladder, queue changes, top 3 queue)",
     "why": "Order-book depth and queue changes are sent only to exchange members' clients. Shown instead: "
            "the best bid and offer queued at each close, from the exchange's daily file.",
     "needs": "a broker login (IPOT, Stockbit) or a paid feed"},
    {"panel": "Broker summary, broker waterline and broker flow per stock",
     "why": "The exchange's public broker file gives one market-wide total per broker, with no per-stock rows and buys "
            "and sells together. Indo Premier's public broker page answered HTTP 502 to a plain request (2026-11-25), so "
            "it is not used. Shown instead: foreign vs domestic for this stock and the session's most active brokers.",
     "needs": "a broker login or a paid feed"},
    {"panel": "Buy / sell pressure by price, aggression (HAKA / HAKI), done detail, bandar gauge",
     "why": "These need every trade with its side (the running trade). Shown instead, both labelled estimates: the "
            "1-minute flow by trade size and a daily close-location estimate.",
     "needs": "a broker login or a paid feed"},
]


def ticker_of(symbol: str) -> str:
    s = str(symbol).strip().upper()
    ex, _, t = s.rpartition(":")
    if ex not in ("", "IDX") or not t.isalnum():
        raise DataError(f"'{symbol}' is not an IDX stock symbol (use IDX:BBRI).")
    return t


def _stamp() -> str:
    """Changes with the exchange's files, the settings or the code the tables are computed from."""
    from lemma.data import foreign

    code = [Path(m.__file__) for m in (brief, bdata, signals, foreign)]
    files = [bdata.CACHE / f"{n}.parquet" for n in ("idx_official", "idx_index", "idx_daily", "outside_daily", "index_history")]
    seen = [(p.name, p.stat().st_mtime_ns) for p in (*files, *(ROOT / "config" / f"{n}.yaml" for n in ("brief", "markets")), *code) if p.exists()]
    return hashlib.md5(repr((pd.__version__, sorted(seen))).encode()).hexdigest()[:12]


def build_context(path: str) -> None:
    """The work of `context()`, in a process of its own: it needs 900 MB for seconds, and the API keeps none of it."""
    from lemma.data import foreign

    mapped.dump((brief.Context.load(), foreign.table()), Path(path))


def context() -> brief.Context:
    """The Brief's loaded data, from a mapped file that is built again when the exchange's files change."""
    from lemma.data import foreign

    global _ctx
    with _lock:
        stamp = _stamp()
        if _ctx is None or _ctx[0] != stamp:
            path = bdata.CACHE / f"context-{stamp}.bin"
            if not path.exists():
                r = subprocess.run([sys.executable, "-W", "ignore", "-c", ("import sys; from lemma.research.stock import build_context; "
                                    "build_context(sys.argv[1])"), str(path)], cwd=ROOT, capture_output=True, text=True, timeout=300, check=False)
                if r.returncode:
                    raise DataError(f"The market tables could not be built: {r.stderr.strip()[-200:]}")
            ctx, flows = mapped.load(path)
            foreign.hold(flows)
            _ctx = (stamp, ctx)
            for old in bdata.CACHE.glob("context-*.bin"):
                if old != path:
                    with suppress(OSError):  # Windows keeps a file that is still mapped: the next rebuild takes it
                        old.unlink()
        return _ctx[1]


def _f(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def _day(d: Any) -> str:
    return pd.Timestamp(d).date().isoformat()


def limits(ref: float, cfg_idx: dict[str, Any], today: str | None = None) -> dict[str, Any]:
    """Upper and lower auto-rejection prices (ARA / ARB) for a reference price, on the tick grid."""
    bands, ticks = active_auto_rejection(cfg_idx["auto_rejection"], today), cfg_idx["tick_size_bands"]
    b = next(x for x in bands["bands"] if x["max"] is None or ref <= x["max"])
    up = ref + b["ara_rp"] if "ara_rp" in b else ref * (1 + b["ara_pct"] / 100)
    dn = ref - b["arb_rp"] if "arb_rp" in b else ref * (1 - b["arb_pct"] / 100)
    tk_up, tk_dn = float(signals.tick(up, ticks)), float(signals.tick(dn, ticks))
    up, dn = float(np.floor(round(up / tk_up, 9)) * tk_up), float(np.ceil(round(dn / tk_dn, 9)) * tk_dn)
    return {"ara": up, "arb": dn, "ara_pct": 100 * (up / ref - 1), "arb_pct": 100 * (dn / ref - 1),
            "valid_until": bands["valid_until"], "provisional": bands["provisional"],
            "tick": float(signals.tick(ref, ticks)),
            "note": "Regular board. A stock on the watch-list board (full call auction) has other limits."}


def snapshot(ctx: brief.Context, t: str, i: int) -> dict[str, Any]:
    p = ctx.p
    def g(k: str) -> float | None:
        return _f(p[k][t].iloc[i]) if k in p else None

    adj = float(p["adj"][t].iloc[i]) or 1.0
    close, vol, value = float(p["raw_close"][t].iloc[i]), g("raw_volume") or 0.0, g("value") or 0.0
    b = ctx.bars(t, i)
    prev = _f(b["close"][i - 1]) if i else None
    listed, lot = g("listed"), float(ctx.idx_cfg.get("lot_size", 100))
    return {
        "date": _day(ctx.dates[i]), "close": close, "prev": prev,
        "change": None if prev is None else close - prev, "change_pct": None if not prev else 100 * (close / prev - 1),
        "open": _f(b["open"][i]) if b["open_known"][i] else None, "high": _f(b["high"][i]), "low": _f(b["low"][i]),
        "volume_shares": vol, "lots": vol / lot, "value": value, "freq": g("freq"),
        "avg_price": value / vol if vol else None, "non_regular_value": g("nr_value"),
        "listed_shares": listed, "market_cap": None if listed is None else listed * close,
        "limits_next": limits(close, ctx.idx_cfg), "limits_today": None if prev is None else limits(prev, ctx.idx_cfg),
        "lot_size": lot, "split_factor": adj,
        "source": "www.idx.id daily stock summary (the exchange's own figures)",
    }


def _since(index: pd.DatetimeIndex, key: str) -> pd.Timestamp:
    """First calendar day of a period ending on the last session: 1M = one month back, like a broker app."""
    last = index[-1]
    if key == "YTD":
        return pd.Timestamp(year=last.year, month=1, day=1)
    return last - OFFSETS[key] + pd.Timedelta(days=1)


def performance(ctx: brief.Context, t: str, i: int) -> dict[str, Any]:
    """Change, low and high per calendar period on split-adjusted prices, with the dates of the extremes. The change
    is measured from the last close before the period starts."""
    b = ctx.bars(t, i)
    c, h, lo = (pd.Series(b[k][: i + 1], index=ctx.dates[: i + 1]).dropna() for k in ("close", "high", "low"))
    last, today = float(c.iloc[-1]), c.index[-1]
    rows = [{"period": "TDY", "change_pct": None if len(c) < 2 else 100 * (last / float(c.iloc[-2]) - 1),
             "from": _day(today), "low": float(lo.iloc[-1]), "low_date": _day(today), "high": float(h.iloc[-1]),
             "high_date": _day(today)}]
    for k in PERIODS:
        start = _since(c.index, k)
        base = c[c.index < start]
        if base.empty:  # the cached history does not reach back that far
            continue
        win_h, win_l = h[h.index >= start], lo[lo.index >= start]
        rows.append({"period": k, "change_pct": 100 * (last / float(base.iloc[-1]) - 1), "from": _day(start),
                     "low": float(win_l.min()), "low_date": _day(win_l.idxmin()),
                     "high": float(win_h.max()), "high_date": _day(win_h.idxmax())})
    year = next((r for r in rows if r["period"] == "1Y"), None)
    tail = c[c.index >= _since(c.index, "1Y")] if year else c
    return {"rows": rows, "last": last, "history_from": _day(c.index[0]),
            "from_52w_high_pct": None if not year else 100 * (last / year["high"] - 1),
            "from_52w_low_pct": None if not year else 100 * (last / year["low"] - 1),
            "path": [[_day(d), float(v)] for d, v in tail.items()],
            "note": ("Prices are adjusted for splits and rights with the exchange's own reference price; cash dividends "
                     "are not adjusted. History starts where the cached exchange files start (" + _day(c.index[0])
                     + "), so 10-year, 15-year and all-time rows are not shown.")}


def foreign(ctx: brief.Context, t: str, i: int) -> dict[str, Any] | None:
    """Foreign buy, sell and net per session and per calendar period. The exchange publishes foreign SHARES; rupiah =
    shares x the day's average price (value / volume). Measured on BUMI, 9 sessions to 2026-11-24, against a broker
    app's figures: 0.4% mean error on the buy value (shares x close gave 1.4%). A period's net inside `FLAT_PCT` of
    its gross flow is called flat, because the estimate cannot tell its sign."""
    p = ctx.p
    if "fbuy" not in p:
        return None
    raw = p["raw_close"][t].iloc[: i + 1]
    val, vol = p["value"][t].iloc[: i + 1], p["raw_volume"][t].iloc[: i + 1]
    avg = (val / vol).where(vol > 0, raw)
    df = pd.DataFrame({"close": raw, "avg": avg, "buy": p["fbuy"][t].iloc[: i + 1] * avg,
                       "sell": p["fsell"][t].iloc[: i + 1] * avg, "value": val}).dropna(subset=["close"])
    df["net"] = df["buy"] - df["sell"]
    df["chg"], df["chg_pct"] = df["close"].diff(), 100 * df["close"].pct_change()

    def period(key: str) -> dict[str, Any] | None:
        start = df.index[-1] if key == "1D" else _since(df.index, key)
        d, base = df[df.index >= start], df[df.index < start]
        if d.empty or (key != "1D" and base.empty):
            return None
        gross = float(d["buy"].sum() + d["sell"].sum())
        net = float(d["net"].sum())
        return {"from": _day(d.index[0]), "sessions": len(d), "buy": float(d["buy"].sum()), "sell": float(d["sell"].sum()),
                "net": net, "flat": gross > 0 and abs(net) < FLAT_PCT / 100 * gross,
                "foreign_share_pct": 100 * gross / (2 * float(d["value"].sum())) if d["value"].sum() else None,
                "total_value": float(d["value"].sum()),  # one-sided: what the exchange reports as traded value
                "price_change_pct": None if base.empty else 100 * (float(d["close"].iloc[-1]) / float(base["close"].iloc[-1]) - 1),
                "net_buy_sessions": int((d["net"] > 0).sum()), "avg_price": float(d["value"].sum() / vol.reindex(d.index).sum())
                if vol.reindex(d.index).sum() else None}

    tail = df.iloc[-260:]
    rows = [{"date": _day(d), "net": float(r.net), "buy": float(r.buy), "sell": float(r.sell), "close": float(r.close),
             "chg": _f(r.chg), "chg_pct": _f(r.chg_pct),
             "buy_share_pct": 100 * float(r.buy) / float(r.value) if r.value else None,
             "sell_share_pct": 100 * float(r.sell) / float(r.value) if r.value else None}
            for d, r in zip(tail.index[::-1], tail.iloc[::-1].itertuples(), strict=True)]
    periods = {k: period(k) for k in FLOW_PERIODS}
    return {"periods": {k: v for k, v in periods.items() if v}, "rows": rows, "flat_pct": FLAT_PCT,
            "note": ("Rupiah figures are the exchange's foreign shares x the day's average price: an estimate, within "
                     "about 0.5% of a broker app's figures where checked. A net smaller than "
                     f"{FLAT_PCT:g}% of the gross flow is shown as flat.")}


QUEUE_SESSIONS = PRESSURE_SESSIONS = 20


def closing_queue(ctx: brief.Context, t: str) -> dict[str, Any] | None:
    """The best bid and offer queued at each close, newest first (the exchange's daily summary, D-051). Level 1 only:
    no depth, no queue changes. A zero side means nothing was queued there, often a stock locked at its price limit."""
    try:
        df = pd.read_parquet(bdata.CACHE / "idx_official.parquet", filters=[("code", "==", t)],
                             columns=["date", "close", "bid", "bid_vol", "offer", "offer_vol"])
    except Exception:  # noqa: BLE001 - files fetched before D-051 have no queue columns
        return None
    df = df.dropna(subset=["bid"]).sort_values("date").tail(QUEUE_SESSIONS)
    if df.empty:
        return None
    lot, ticks = float(ctx.idx_cfg.get("lot_size", 100)), ctx.idx_cfg["tick_size_bands"]
    rows = []
    for r in df.iloc[::-1].itertuples():
        bid, offer = (_f(r.bid) or None), (_f(r.offer) or None)  # 0 = nothing queued on that side
        bv, ov = (_f(r.bid_vol) or 0.0) if bid else 0.0, (_f(r.offer_vol) or 0.0) if offer else 0.0
        rows.append({"date": _day(r.date), "close": _f(r.close), "bid": bid, "bid_lots": bv / lot, "offer": offer,
                     "offer_lots": ov / lot, "bid_share_pct": 100 * bv / (bv + ov) if bv + ov else None,
                     "spread_ticks": round((offer - bid) / float(signals.tick(bid, ticks))) if bid and offer else None})
    return {"rows": rows, "lot_size": lot,
            "note": "The best bid and offer left in the queue when the market closed, with the lots waiting at each "
                    "(the exchange's daily stock summary). One level only: depth below them, queue changes and who "
                    "placed the orders are not public. \u201cNone\u201d = nothing queued on that side, which happens when "
                    "a stock closes locked at its upper (no offers) or lower (no bids) price limit. Bid share = bid lots "
                    "\u00f7 (bid + offer lots) at the close: a thin read of which side was waiting, not of who traded."}


def pressure(ctx: brief.Context, t: str, i: int) -> dict[str, Any] | None:
    """Daily buy / sell pressure ESTIMATE from the official range: close-location value (where the close sits between
    the day's low and high, -1 to +1) x value traded. Not trades and not aggression; labelled as such."""
    b = ctx.bars(t, i)
    val = ctx.p["value"][t].to_numpy()[: i + 1]
    rows = []
    for k in range(i, -1, -1):
        h, lo, c, v = b["high"][k], b["low"][k], b["close"][k], val[k]
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c) and np.isfinite(v)) or v <= 0:
            continue
        clv = 0.0 if h == lo else ((c - lo) - (h - c)) / (h - lo)
        rows.append({"date": _day(ctx.dates[k]), "clv": float(clv), "value": float(v), "net": float(clv * v)})
        if len(rows) == PRESSURE_SESSIONS:
            break
    if not rows:
        return None
    s5, s20 = sum(r["net"] for r in rows[:5]), sum(r["net"] for r in rows)
    return {"rows": rows, "net_5": s5, "net_20": s20, "positive": sum(r["net"] > 0 for r in rows),
            "value_20": sum(r["value"] for r in rows),
            "note": "Estimate from each session's official high, low and close: a close at the day's high counts the "
                    "whole value traded as buying pressure, at the low as selling, in the middle as neither. It reads "
                    "where the day ended, not who was aggressive: a broker's running trade (HAKA / HAKI) is not public."}


def brokers_today(ctx: brief.Context, i: int, top: int = 10) -> dict[str, Any] | None:
    """The session's most active brokers, MARKET-WIDE (all stocks together, buys and sells in one total): the only
    broker figures the exchange publishes for free. Context for the session, not this stock's broker flow."""
    df = bdata.brokers()
    if df is None or df.empty:
        return None
    day = pd.Timestamp(ctx.dates[i])
    d = df[df["date"] == day]
    if d.empty:
        return None
    total = float(d["value"].sum()) or 1.0
    d = d.sort_values("value", ascending=False).head(top)
    return {"date": _day(day), "rows": [{"code": r.code, "name": str(r.name).title() if str(r.name).isupper() else str(r.name), "value": float(r.value),
                                         "share_pct": 100 * float(r.value) / total, "freq": _f(r.freq)} for r in d.itertuples()],
            "note": "All stocks together, one total per broker (bought and sold combined), from the exchange's daily broker "
                    "summary. Which brokers bought or sold THIS stock is not public."}


def market_link(ctx: brief.Context, t: str, i: int, n: int = 250) -> dict[str, Any] | None:
    """How the stock has moved with the IHSG over the last `n` sessions: beta, the share of its moves the index explains,
    and what it did on the index's big days. Past co-movement for sizing and for reading the IHSG call; not a forecast."""
    s = ctx.p["close"][t].iloc[max(0, i - n):i + 1].pct_change()
    m = ctx.index["close"].iloc[max(0, i - n):i + 1].pct_change()
    d = pd.concat({"s": s, "m": m}, axis=1).dropna()
    if len(d) < 120 or not d["m"].var() > 0 or not d["s"].var() > 0:
        return None
    beta = float(d["s"].cov(d["m"]) / d["m"].var())
    corr = float(d["s"].corr(d["m"]))
    resid = float((d["s"] - beta * d["m"]).std() * 100)

    def side(part: pd.DataFrame, down: bool) -> dict[str, Any] | None:
        if len(part) < 10:
            return None
        return {"days": len(part), "ihsg_avg_pct": float(100 * part["m"].mean()), "stock_avg_pct": float(100 * part["s"].mean()),
                "same_way": float(((part["s"] < 0) if down else (part["s"] > 0)).mean())}

    return {"sessions": len(d), "beta": beta, "corr": corr, "r2": corr * corr, "own_noise_pct": resid,
            "ihsg_down": side(d[d["m"] <= -0.01], True), "ihsg_up": side(d[d["m"] >= 0.01], False),
            "per_1pct": beta, "from": _day(d.index[0])}


def stats_of(close: pd.Series, bars: int = 1000) -> dict[str, Any] | None:
    """Time-series tests on the last `bars` closes (quant/diagnostics.py): does the price trend, revert or wander, do
    its moves cluster, how fat are its tails. Flat days (no trade, close unchanged) fake negative autocorrelation, so
    their share is reported beside the reading. Shared with the coin analysis (research/coin.py)."""
    from lemma.quant import diagnostics as dg

    c = close.dropna().iloc[-bars:]
    if len(c) < 250:
        return None
    try:
        p = dg.profile(c, bars)
    except ValueError:
        return None
    flat = float((c.pct_change().dropna() == 0).mean())
    return {"from": _day(c.index[0]), "sessions": len(c), "regime": p["regime"], "hurst": p["hurst"],
            "vr": p["vr"], "lb_returns": p["lb_returns"], "lb_squared": p["lb_squared"], "jb": p["jb"],
            "adf_price": p["adf_price"], "readings": p["readings"], "flat_share": flat, "stale_warning": flat > 0.2}


def statistics(ctx: brief.Context, t: str, i: int, bars: int = 1000) -> dict[str, Any] | None:
    """`stats_of` on the closes up to the as-of session, plus which strategy family that behaviour suits."""
    out = stats_of(ctx.p["close"][t].iloc[: i + 1], bars)
    if out:
        out["fits"] = {"trending": "trend and breakout strategies (52-Week High, Calm Uptrend, Wave 3)",
                       "mean-reverting": "pullback and dip strategies (ABC Pullback, Harmonic PRZ, Gap-Down Reversal)",
                       "random walk": "no family by its own price behaviour: a strategy needs a filter (breadth, "
                                      "foreign flow)"}[out["regime"]]
    return out


def setups(ctx: brief.Context, t: str, i: int, grades: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Every live IDX strategy against this stock's last closed bar: fired or not, its grade, and a full plan when
    the strategy is graded well enough to make a Brief pick (config/brief.yaml -> picks.min_grade)."""
    from lemma.screener import hunt

    floor = str(ctx.cfg["picks"].get("min_grade", "C"))
    r = brief.day_frame(ctx, i)
    liquid = t in r.index
    rows, plans = [], []
    for s in picks.strategies(floor, grades):
        fired, err = None, None
        try:
            df = picks._frame(ctx, i, t, s["tf"]) if s["kind"] == "swing" else None  # intraday: no fetch on a page load
            sig = hunt.strategy_signal(s["spec"], df, "long", 1) if df is not None and len(df) >= picks.MIN_BARS else None
            fired = bool(sig) if df is not None else None
            if sig and s["eligible"] and liquid:
                plans.append(picks.one(ctx, i, t, s, sig, r.loc[t]))
        except (ValueError, KeyError, ArithmeticError) as e:
            err = str(e)[:160]
        rows.append({**{k: s[k] for k in ("name", "spec", "tf", "kind", "grade", "eligible", "oos_trades",
                                          "oos_expectancy_r", "tested_on", "why")}, "fired": fired, "error": err})
    tier = None if not liquid else {"tier": str(r.loc[t, "tier"]), "flow_label": str(r.loc[t, "label"]),
                                     "rvol": _f(r.loc[t, "rvol"]), "atr_pct": _f(100 * r.loc[t, "atrp"]),
                                     "value20": _f(r.loc[t, "value20"])}
    return {"min_grade": floor, "strategies": rows, "plans": plans, "liquid": liquid, "brief": tier,
            "note": ("A plan is shown only when a strategy graded " + floor + " or better fired on the last close. "
                     "Intraday (1-hour) strategies are checked in the Brief's picks, not here.")}


def concept_table(ctx: brief.Context, t: str, i: int, st: dict[str, Any],
                  grades: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Every idea in the concept library on this stock's last closed daily bar, beside what Lemma measured for it on
    IDX: the quoted result from its vault note and the grades of the strategies that use it (research/concepts.py)."""
    from lemma.research import concepts

    df = picks._frame(ctx, i, t, "1d")
    fired = {s["spec"] for s in st["strategies"] if s["fired"]}
    return concepts.table(df if df is not None and len(df) >= picks.MIN_BARS else None, "idx", fired, grades)


def summary(out: dict[str, Any]) -> dict[str, Any]:
    """The verdict first (Blockworks' "key insights" slot): a bias, at most five facts with their numbers, what is
    wrong, what to do, and what to watch. Fixed rules on the sections above; no model writes this."""
    snap, perf, fgn, st, pack = out["snapshot"], out["performance"], out.get("foreign"), out["setups"], out.get("pack")
    fin, own = out.get("financials") or {}, out.get("ownership") or {}
    v = (pack or {}).get("verdict") or {}
    insights: list[dict[str, str]] = []
    wrong: list[str] = []
    watch: list[str] = []

    def add(title: str, text: str, tone: str = "neutral") -> None:
        insights.append({"title": title, "text": text, "tone": tone})

    if v:
        add("Technical read", f"{v['bias']}, score {v['score']:g}/{v['max']:g}. {v.get('conclusion', '')}".strip(), v.get("tone", "neutral"))
        if v.get("decision_level"):
            watch.append(f"Decision level {v['decision_level']:,.0f}" + (f"; structural risk line {v['risk_line']:,.0f}" if v.get("risk_line") else ""))
    y = next((r for r in perf["rows"] if r["period"] == "1Y"), None)
    if y:
        add("Where price is", f"{y['change_pct']:+.1f}% over one year, {perf['from_52w_high_pct']:+.1f}% from the 52-week high "
            f"{y['high']:,.0f} ({y['high_date']}) and {perf['from_52w_low_pct']:+.1f}% above the low {y['low']:,.0f} ({y['low_date']}).",
            "bad" if y["change_pct"] < -20 else "good" if y["change_pct"] > 20 else "neutral")
        if perf["from_52w_high_pct"] is not None and perf["from_52w_high_pct"] < -50:
            wrong.append(f"Price is {-perf['from_52w_high_pct']:.0f}% below its 52-week high: a broken trend until a higher low holds.")
    m = ((fgn or {}).get("periods") or {}).get("1M")
    if m:
        tone = "neutral" if m["flat"] else "good" if m["net"] > 0 else "bad"
        add("Foreign flow", ("About flat" if m["flat"] else f"Net {m['net'] / 1e9:+,.1f}B") + f" over the last month "
            f"({m['sessions']} sessions, ≈; bought {m['buy'] / 1e9:,.0f}B, sold {m['sell'] / 1e9:,.0f}B), net buyers on "
            f"{m['net_buy_sessions']} of them; foreigners are {m['foreign_share_pct']:.0f}% of turnover.", tone)
        d1 = (fgn["periods"].get("1D") or {})
        if d1 and snap.get("change_pct") is not None and d1["net"] < 0 < snap["change_pct"] and abs(d1["net"]) > 0.05 * snap["value"]:
            wrong.append(f"Price rose {snap['change_pct']:+.1f}% while foreigners net sold {abs(d1['net']) / 1e9:,.1f}B (≈) that day: "
                         "the rise was absorbed by foreign selling.")
        watch.append("Foreign net flow turning positive for several sessions in a row")
    qual, bands = out.get("quality") or {}, out.get("bands") or {}
    wrong += ((out.get("exchange") or {}).get("flags") or [])[:2]  # the exchange's own warning comes first
    wrong += (qual.get("flags") or [])[:2]  # where the profit came from outranks the ratio warnings
    wrong += ((out.get("concepts") or {}).get("warnings") or [])[:1]  # an idea in play that the vault measured as failing
    wrong += (fin.get("flags") or [])[:3]
    if fin.get("headline"):
        add("Fundamentals", fin["headline"], fin.get("tone", "neutral"))
    if qual.get("headline"):
        add("Earnings quality", qual["headline"], qual.get("tone", "neutral"))
    if bands.get("now"):
        lv = bands["levels"]
        watch.append(f"Price band now: {bands['now']} (main support {lv['main_support']:,.0f}, risk limit {lv['risk_limit']:,.0f}, "
                     f"first target {lv['first_target']:,.0f})")
    if own.get("headline"):
        add("Ownership", own["headline"], "neutral")
    plans = st["plans"]
    if plans:
        p = plans[0]
        do = (f"A graded setup fired: {p['strategy']['name']} (grade {p['strategy']['grade']}). Entry next open near "
              f"{p['plan']['entry']:,.0f}, stop {p['plan']['stop']:,.0f}, exits "
              + ", ".join(f"{x['label']} {x['price']:,.0f}" for x in p["plan"]["targets"]) + ". Paper only.")
    else:
        fired = [s["name"] for s in st["strategies"] if s["fired"]]
        do = ("No trade plan: no strategy graded " + st["min_grade"] + " or better fired on the last close"
              + (f" ({', '.join(fired)} fired but {'is' if len(fired) == 1 else 'are'} graded below it)." if fired else ".")
              + " Wait for the decision level or a graded setup; do not buy on the read alone.")
    if not st["liquid"]:
        wrong.append("Below the Brief's liquidity floor (Rp10B a day median, price Rp100+): spreads and fills are a real cost here.")
    lim = snap["limits_next"]
    watch.append(f"Next session's price limits: {lim['arb']:,.0f} to {lim['ara']:,.0f} ({lim['arb_pct']:+.0f}% / {lim['ara_pct']:+.0f}%)")
    for a in ((out.get("actions") or {}).get("upcoming") or [])[:2]:
        watch.append(f"{a.get('date', '')}: {a.get('title', '')}".strip(": "))
    return {"bias": v.get("bias") or "No technical read", "tone": v.get("tone") or "neutral",
            "score": v.get("score"), "max": v.get("max"), "insights": insights[:6], "wrong": wrong[:5], "do": do,
            "watch": watch[:7], "scenarios": (pack or {}).get("scenarios") or []}


STOCK_METHOD = ("The range is how much IDX stocks like this one (calm, middle or wild) usually move over that time, scaled by how much "
                "this one moves now. The chance of a rise is how often it rose over that time before, mixed with stocks like it. "
                "Measured on the exchange's own files, delisted stocks included; the 1 and 3 year records use stocks still listed "
                "today, which flatters them. The IHSG's trend, breadth, foreign buying, momentum and profit were tested for "
                "direction: none beat the simple guess. Dividends are not counted.")


def horizons(ctx: brief.Context, t: str, i: int) -> dict[str, Any] | None:
    """Where the stock may close in a day to three years (brief/horizons.py): ranges and base rates, no call. None for a
    stock the study would not have forecast: no trade in the newest session (suspended, delisted, or nobody bought), under
    120 sessions, or traded on fewer than 5 of the last 20."""
    from lemma.brief import floors
    from lemma.brief import horizons as hz
    from lemma.research import stock_horizons as sh
    from lemma.screener.hunt import idx_tick

    raw, close = ctx.p["raw_close"][t].iloc[: i + 1], ctx.p["close"][t].iloc[: i + 1]
    close = (close * float(raw.iloc[-1]) / float(close.iloc[-1])).dropna()  # split-adjusted, in today's price units
    value, traded = ctx.p["value"][t].iloc[: i + 1], ctx.p["volume"][t].iloc[: i + 1] > 0
    if i != len(ctx.p["raw_close"]) - 1 or not traded.iloc[-1] or len(close) < 120 or int(traded.iloc[-20:].sum()) < 5:
        return None
    p = sh.floored(hz.parts(hz.level(close)))
    fam = sh.family_of(value.iloc[-60:].median(), float(raw.iloc[-1]), float(np.sqrt(p["slow"].iloc[-1])))[0]
    out = hz.view(f"IDX:{t}", ctx.names.get(t, "") or t, close, hz.fitted("idx_stock")["families"][fam], p=p, method=STOCK_METHOD)
    if out is None:
        return None
    for r in out["rows"]:  # a price the exchange can print, never under Rp 1
        for k in ("lo80", "lo50", "mid", "hi50", "hi80"):
            r[k] = max(1.0, round(r[k] / idx_tick(r[k])) * idx_tick(r[k]))
    out["verdict"] = hz.verdict(out["rows"], out["unit"])
    out["floor"] = floors.of_idx(close, value)
    for r in out["floor"]["rows"]:  # rounded down to a price the exchange can print
        r["low"] = max(1.0, r["low"] // idx_tick(r["low"]) * idx_tick(r["low"]))
        r["pct"] = 100 * (r["low"] / out["price"] - 1)
    return out


def build(symbol: str, with_pack: bool = True, with_company: bool = True) -> dict[str, Any]:
    t = ticker_of(symbol)
    ctx = context()
    if t not in ctx.p["close"].columns:
        raise DataError(f"IDX:{t} is not in the exchange's daily files Lemma has cached.")
    ok = ctx.p["raw_close"][t].notna()
    if not ok.any():
        raise DataError(f"IDX:{t} has no traded session in the cached exchange files.")
    i = int(np.flatnonzero(ok.to_numpy())[-1])
    from lemma.backtest import grade as grademod
    from lemma.research import quality

    # Bars closed at the as-of session only. `close`, `high` and `low` are split-adjusted (measured 2026-11-26: close is
    # always inside [low, high], raw_close is not), so old levels are in today's price units; rescale to the screen price.
    px = {k: ctx.p[k][t].iloc[: i + 1] for k in ("close", "high", "low")}
    unit = float(ctx.p["raw_close"][t].iloc[i]) / float(px["close"].iloc[-1])
    tech = quality.technical(px["close"] * unit)
    snap = snapshot(ctx, t, i)
    fx = ctx.outside.get("USDIDR=X")
    rate = _f(fx["close"].iloc[i]) if fx is not None else None

    def pack_of() -> dict[str, Any]:
        from lemma.research import pack
        return pack.build(f"IDX:{t}")

    def company_of() -> dict[str, Any]:
        from lemma.research import idx_company
        return idx_company.sections(t, snap=snap, usd_idr=rate, tech=tech)

    net = ThreadPoolExecutor(2)  # both wait on other people's servers, so they start before the local maths below
    pack_wait = net.submit(pack_of) if with_pack else None
    company_wait = net.submit(company_of) if with_company else None
    net.shutdown(wait=False)
    grades = grademod.kept_grades()  # the setups and the concepts section both join on it
    out: dict[str, Any] = {
        "symbol": f"IDX:{t}", "ticker": t, "name": ctx.names.get(t, ""), "as_of": _day(ctx.dates[i]),
        "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), "errors": [],
        "stale": i != len(ctx.dates) - 1,  # the stock did not trade on the newest cached session
        "snapshot": snap, "performance": performance(ctx, t, i), "foreign": foreign(ctx, t, i),
        "setups": setups(ctx, t, i, grades), "queue": closing_queue(ctx, t), "pressure": pressure(ctx, t, i),
        "market_link": market_link(ctx, t, i), "statistics": statistics(ctx, t, i),
        "brokers": brokers_today(ctx, i), "pack": None, "company": None, "ownership": None, "financials": None,
        "quality": None, "bands": None, "horizons": None, "exchange": None, "actions": None, "unavailable": UNAVAILABLE,
        "sources": ["www.idx.id daily stock summary: prices, value, foreign buy and sell, listed shares"],
    }
    from lemma.data import notations

    try:
        out["horizons"] = horizons(ctx, t, i)
    except Exception as e:  # noqa: BLE001 - one section; the analysis stands without it
        out["errors"].append(f"Forecast ranges: {type(e).__name__}: {str(e)[:160]}")
    try:  # the concept library read on this stock: local bars and saved grades, no request
        out["concepts"] = concept_table(ctx, t, i, out["setups"], grades)
    except Exception as e:  # noqa: BLE001 - one section; the analysis stands without it
        out["concepts"] = None
        out["errors"].append(f"Concepts: {type(e).__name__}: {str(e)[:160]}")
    try:  # the exchange's listing board and special notations (two small requests, cached a day)
        marks = notations.load()
        out["exchange"] = {"board": (marks.get(t) or {}).get("board"), "notations": (marks.get(t) or {}).get("notations") or [],
                           "flags": notations.flags(t, marks)}
        out["sources"].append("www.idx.id securities list and special notations: listing board, notation letters")
    except Exception as e:  # noqa: BLE001 - a label; the analysis stands without it
        out["errors"].append(f"Exchange notations: {type(e).__name__}: {str(e)[:120]}")

    out["bands"] = quality.bands(px["close"] * unit, px["high"] * unit, px["low"] * unit)
    if pack_wait:
        try:
            out["pack"] = pack_wait.result()
            out["sources"] += out["pack"].get("sources") or []
        except Exception as e:  # noqa: BLE001 - the tab still shows the exchange data without the pack
            out["errors"].append(f"Research pack: {type(e).__name__}: {str(e)[:160]}")
    if company_wait:
        try:
            for k, v in company_wait.result().items():
                if k == "errors":
                    out["errors"] += v
                elif k == "sources":
                    out["sources"] += v
                elif k == "unavailable":
                    out["unavailable"] = out["unavailable"] + v
                else:
                    out[k] = v
        except ImportError:
            out["errors"].append("Company data is not wired in yet.")
        except Exception as e:  # noqa: BLE001
            out["errors"].append(f"Company data: {type(e).__name__}: {str(e)[:160]}")
    out["memo"] = None
    if with_company:
        try:  # the statements explained in words, for the research file (D-222)
            from lemma.research import idx_company, memo
            sector = next((x["value"] for x in (out["company"] or {}).get("tiles") or [] if x["label"] == "Sector"), "")
            out["memo"] = memo.write(out, idx_company._statements(t) if out["financials"] else {}, rate, bank=sector.strip().lower() == "keuangan")
        except Exception as e:  # noqa: BLE001 - one section; the analysis stands without it
            out["errors"].append(f"Research file text: {type(e).__name__}: {str(e)[:160]}")
    out["summary"] = summary(out)
    return sanitize(out)


def path_for(symbol: str) -> Path:
    return OUT / f"IDX-{ticker_of(symbol)}.json"


def write(symbol: str) -> Path:
    b = build(symbol)
    p = path_for(symbol)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    return p


def saved(symbol: str) -> dict[str, Any] | None:
    p = path_for(symbol)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
