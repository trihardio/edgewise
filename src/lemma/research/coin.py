"""Coin analysis for one Binance or Bybit coin: the Brief's "Coin analysis" page (GET /api/coin/analysis).

    build(symbol)     everything the page shows, as one JSON-safe dict
    write / saved     data/cache/coin/<EXCHANGE>-<TICKER>.json

The crypto twin of research/stock.py: built by code from free public data, no AI. Sections:

    summary       verdict first: bias, score, what is wrong, what to do, what to watch
    performance   change, low and high per period, with dates (closed daily bars)
    derivatives   funding, perp premium and taker-buy share from Binance's public futures data (None with no perp)
    market        Bitcoin's own trend: the long filter of Lemma's crypto trend strategies
    statistics    time-series tests on the coin's closes: trends, reverts or wanders
    setups        every crypto strategy that is not retired against the last closed bar, both sides, with its grade
    concepts      every idea in the concept library read on the last closed bar, beside what was measured for crypto
    pack          the research pack (levels, cost distribution, taker flow, evidence matrix, scenarios)

Crypto is two-sided: a strategy is checked long and short. A plan is shown only when a graded strategy fired; the
figures are the strategy's own stop and target on the last close. Paper only: nothing here places an order.
Every figure is the exchange's or arithmetic on it. A section that cannot be built is None and named in `errors`.
"""

from __future__ import annotations

import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.core.jsonsafe import sanitize
from lemma.data.market import ROOT, DataError

OUT = ROOT / "data" / "cache" / "coin"
BARS = 1100  # daily bars: 1,000 for the time-series tests and the 250-bar highs, plus warm-up
PERIODS = (("1W", 7), ("1M", 30), ("3M", 90), ("6M", 180), ("1Y", 365))
VENUES = ("BINANCE", "BYBIT")


def key_of(symbol: str) -> str:
    """`BINANCE:SOLUSDT` (or `.P` for the perpetual), upper-cased. Anything else is refused."""
    s = str(symbol).strip().upper()
    venue, _, ticker = s.partition(":")
    if venue not in VENUES or not ticker.replace(".P", "").isalnum():
        raise DataError(f"{symbol}: the coin analysis needs a Binance or Bybit symbol, like BINANCE:SOLUSDT.")
    return s


def _f(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _day(d: Any) -> str:
    return pd.Timestamp(d).strftime("%Y-%m-%d")


def performance(df: pd.DataFrame) -> dict[str, Any]:
    """Change, low and high over each period of closed daily bars (a coin trades every day, so a period is a bar count)."""
    c, last = df["close"], float(df["close"].iloc[-1])
    rows = []
    for name, n in PERIODS:
        if len(df) <= n:
            continue
        w = df.iloc[-n:]
        ref = float(c.iloc[-n - 1])
        rows.append({"period": name, "change_pct": 100 * (last / ref - 1), "low": float(w["low"].min()),
                     "low_date": _day(w["low"].idxmin()), "high": float(w["high"].max()), "high_date": _day(w["high"].idxmax())})
    y = df.iloc[-365:]
    return {"rows": rows, "last": last, "listed_days": len(df),
            "from_52w_high_pct": 100 * (last / float(y["high"].max()) - 1),
            "from_52w_low_pct": 100 * (last / float(y["low"].min()) - 1)}


def derivatives(df: pd.DataFrame) -> dict[str, Any] | None:
    """Funding, perp premium and taker-buy share on the last closed bar, through the same DSL functions the strategies
    call (strategies/expr.py: funding, basis, taker). None when the coin has no Binance perpetual."""
    from lemma.strategies.expr import Evaluator

    ev = Evaluator(df.tail(400))  # the longest reading looks back 187 days; the full history was 31 downloads

    def last(expr: str) -> float | None:
        try:
            return _f(ev.eval(expr).iloc[-1])
        except Exception:  # noqa: BLE001 - no perp, or the futures API refused: the figure is absent, not zero
            return None

    out = {"funding_7d_pct_8h": last("funding(7)"), "funding_rank_180": last("pct_rank(funding(7), 180)"),
           "basis_1d_pct": last("basis(1)"), "taker_buy_share": last("taker(1)")}
    if all(v is None for v in out.values()):
        return None
    f = out["funding_7d_pct_8h"]
    out["funding_yearly_pct"] = None if f is None else f * 3 * 365  # three settlements a day
    out["note"] = ("Funding is what a long pays a short every 8 hours (negative: shorts pay). Premium is the perpetual's "
                   "price over the index. Taker-buy share is the part of the day's volume bought at market (Binance "
                   "perpetual bars only). Context: none of these alone passed Lemma's crypto tests as a signal.")
    return out


def market(df: pd.DataFrame) -> dict[str, Any] | None:
    """Bitcoin's trend on the same closed bar: above or below its 200-day and 50-day averages."""
    from lemma.strategies.expr import Evaluator

    ev = Evaluator(df)
    try:
        above200 = ev.eval("btc('close > sma(close, 200)')").iloc[-1]
        above50 = ev.eval("btc('close > sma(close, 50)')").iloc[-1]
    except Exception:  # noqa: BLE001
        return None
    if pd.isna(above200):
        return None
    return {"btc_above_200d": bool(above200), "btc_above_50d": None if pd.isna(above50) else bool(above50),
            "note": "Bitcoin above its 200-day average is the long filter of Lemma's crypto trend strategies "
                    "(`btc('close > sma(close, 200)')`). Those strategies were retired after their pooled tests "
                    "(D-138, D-150), so this is context, not a signal."}


def setups(symbol: str, df: pd.DataFrame, now: float, grades: list[dict[str, Any]]) -> dict[str, Any]:
    """Every crypto strategy that is not retired against this coin's last closed bar, long and short, with its grade.
    A fired strategy gives its own stop and target on the last close; whether it is tradable is the grade's call."""
    from lemma.screener import hunt

    floor = str((yaml.safe_load((ROOT / "config" / "brief.yaml").read_text(encoding="utf-8")) or {})
                .get("picks", {}).get("min_grade", "C"))  # the same floor the stock page and the Brief's picks use
    close = float(df["close"].iloc[-1])
    frames: dict[str, pd.DataFrame] = {"1d": df}
    rows, plans = [], []
    for s in hunt.strategies_for("crypto", grades):
        g = s["grade_info"] or {}
        best = g["results"][0] if g.get("results") else {}
        row = {"spec": s["spec"], "name": s["name"], "tf": s["tf"], "grade": g.get("grade"),
               "eligible": bool(g) and hunt.grade_ok(g.get("grade"), floor), "oos_trades": best.get("trades"),
               "oos_expectancy_r": best.get("expectancy_r"), "tested_on": best.get("symbol"),
               "fired": None, "fired_long": None, "fired_short": None, "error": None}
        try:
            if s["tf"] not in frames:
                frames[s["tf"]] = hunt._bars_crypto(symbol, s["tf"], 600, now)
            bars = frames[s["tf"]]
            if len(bars) >= 60:
                for side in ("long", "short"):
                    sig = hunt.strategy_signal(s["spec"], bars, side, 1)
                    row[f"fired_{side}"] = bool(sig)
                    if sig and row["eligible"]:
                        d, tgt = sig["stop_dist"], sig.get("target_dist")
                        k = 1 if side == "long" else -1
                        px = float(bars["close"].iloc[-1])
                        plans.append({"strategy": {"name": s["name"], "grade": g.get("grade"), "spec": s["spec"]},
                                      "side": side, "entry": px, "stop": px - k * d,
                                      "target": None if tgt is None else px + k * tgt,
                                      "rr": None if tgt is None else tgt / d})
                row["fired"] = bool(row["fired_long"] or row["fired_short"])
        except Exception as e:  # noqa: BLE001 - one strategy's data gap must not empty the page
            row["error"] = f"{type(e).__name__}: {str(e)[:140]}"
        rows.append(row)
    retired = hunt.strategies_for("crypto", grades, retired=True)
    return {"min_grade": floor, "strategies": rows, "plans": plans, "last_close": close, "retired": len(retired),
            "note": (f"A plan needs a strategy graded {floor} or better that fired on the last closed bar. "
                     f"{len(retired)} crypto strategies were retired or rejected after their tests; they are listed "
                     "under Concepts with their grades.")}


def summary(out: dict[str, Any]) -> dict[str, Any]:
    """The verdict first, by fixed rules on the sections above (no model writes this): a bias, the facts with their
    numbers, what is wrong, what to do, what to watch."""
    perf, st, pack = out["performance"], out["setups"], out.get("pack")
    drv, mkt, con = out.get("derivatives") or {}, out.get("market") or {}, out.get("concepts") or {}
    v = (pack or {}).get("verdict") or {}
    insights: list[dict[str, str]] = []
    wrong: list[str] = []
    watch: list[str] = []

    def add(title: str, text: str, tone: str = "neutral") -> None:
        insights.append({"title": title, "text": text, "tone": tone})

    if v:
        add("Technical read", f"{v['bias']}, score {v['score']:g}/{v['max']:g}. {v.get('conclusion', '')}".strip(), v.get("tone", "neutral"))
        if v.get("decision_level"):
            watch.append(f"Decision level {v['decision_level']:,.6g}" + (f"; structural risk line {v['risk_line']:,.6g}" if v.get("risk_line") else ""))
    y = next((r for r in perf["rows"] if r["period"] == "1Y"), None) or (perf["rows"][-1] if perf["rows"] else None)
    if y:
        add("Where price is", f"{y['change_pct']:+.1f}% over {y['period']}, {perf['from_52w_high_pct']:+.1f}% from the 52-week high and "
            f"{perf['from_52w_low_pct']:+.1f}% above the 52-week low.",
            "bad" if y["change_pct"] < -20 else "good" if y["change_pct"] > 20 else "neutral")
        if perf["from_52w_high_pct"] < -50:
            wrong.append(f"Price is {-perf['from_52w_high_pct']:.0f}% below its 52-week high: a broken trend until a higher low holds.")
    if mkt:
        up = mkt["btc_above_200d"]
        add("Bitcoin", f"Bitcoin closed {'above' if up else 'below'} its 200-day average"
            + ("" if mkt["btc_above_50d"] is None else f" and {'above' if mkt['btc_above_50d'] else 'below'} its 50-day average") + ".",
            "good" if up else "bad")
        if not up:
            wrong.append("Bitcoin is below its 200-day average: the long filter of Lemma's crypto trend strategies is off.")
    if drv.get("funding_7d_pct_8h") is not None:
        f, rank = drv["funding_7d_pct_8h"], drv.get("funding_rank_180")
        add("Funding", f"{f:+.4f}% per 8 hours over the last 7 days (about {drv['funding_yearly_pct']:+.0f}% a year for a long)"
            + ("" if rank is None else f", higher than {rank:.0f}% of the last 180 days") + ".",
            "bad" if rank is not None and rank > 90 else "neutral")
        if rank is not None and rank > 90:
            wrong.append("Funding is in its top 10% of the last 180 days: longs are crowded and pay to hold.")
    if con.get("headline"):
        add("Ideas in play", con["headline"])
    wrong += (con.get("warnings") or [])[:2]
    plans = st["plans"]
    if plans:
        p = plans[0]
        do = (f"A graded setup fired: {p['strategy']['name']} (grade {p['strategy']['grade']}), {p['side']}. Entry near "
              f"{p['entry']:,.6g}, stop {p['stop']:,.6g}" + (f", target {p['target']:,.6g} ({p['rr']:.1f}R)" if p["target"] else "")
              + ". Paper only.")
    else:
        fired = [s["name"] for s in st["strategies"] if s["fired"]]
        live = len(st["strategies"])
        do = ((f"No trade plan: {live} crypto {'strategy is' if live == 1 else 'strategies are'} still in testing and "
               f"none graded {st['min_grade']} or better fired on the last closed bar")
              + (f" ({', '.join(fired)} fired below that grade)." if fired else ".")
              + f" {st['retired']} others were retired after failing their tests. Do not trade on the read alone.")
    return {"bias": v.get("bias") or "No technical read", "tone": v.get("tone") or "neutral", "score": v.get("score"),
            "max": v.get("max"), "insights": insights[:6], "wrong": wrong[:5], "do": do, "watch": watch[:7],
            "scenarios": (pack or {}).get("scenarios") or []}


BRIEF_COINS = {"BTC", "ETH", "SOL"}  # the crypto brief forecasts these from their full history: the page shows the same one
COIN_METHOD = ("The range is how much coins usually move over that time, scaled by how much this one moves now. All coins share one "
               "set of numbers, measured on every coin that traded, dead ones included. The 1 year range is volatility alone, "
               "centred on today's price, because coins hold too few separate years; for the same reason there is no 3 year one. Trend, volatility, funding, "
               "Bitcoin's trend and the share of coins rising were tested for direction: none beat the simple guess.")


def horizons(sym: str, df: pd.DataFrame) -> dict[str, Any] | None:
    """Where the coin may be in a day to three years (brief/horizons.py): ranges and base rates, no call."""
    from lemma.brief import floors
    from lemma.brief import horizons as hz
    from lemma.research import coin_horizons

    base = sym.partition(":")[2].removesuffix(".P").removesuffix("USDT")
    if base in BRIEF_COINS:
        got = next((i for i in hz.markets("crypto")["items"] if i["symbol"] == f"BINANCE:{base}USDT"), None)
        if got:
            return got
    close = df["close"].dropna()
    swap = np.flatnonzero(np.diff(close.index.to_numpy()) > np.timedelta64(3, "D"))
    if len(swap):  # trading stopped for days: a token swap or a new coin under the old name, so only what came after counts
        close = close.iloc[swap[-1] + 1:]
    fit = coin_horizons.inputs(close, hz.fitted("coin"))
    out = hz.view(sym, base, close, fit["family"], crypto=True, key=fit["key"], p=fit["p"], method=COIN_METHOD)
    return out and {**out, "floor": floors.of_coin(base, close)}


def build(symbol: str, with_pack: bool = True, now: float | None = None) -> dict[str, Any]:
    from lemma.backtest import grade as grademod
    from lemma.research import concepts, stock
    from lemma.screener import hunt

    sym = key_of(symbol)
    grades = grademod.kept_grades()  # the setups and the concepts section both join on it
    now = time.time() if now is None else now
    df = hunt._bars_crypto(sym, "1d", BARS, now)  # closed daily bars only: today's forming bar is dropped
    if len(df) < 30:
        raise DataError(f"{sym}: fewer than 30 closed daily bars, too new for an analysis.")
    df.attrs.setdefault("symbol", sym)
    pack_wait = None
    if with_pack:  # waits on other people's servers, so it starts before the local maths below
        from lemma.research import pack
        net = ThreadPoolExecutor(1)
        pack_wait = net.submit(pack.build, sym)
        net.shutdown(wait=False)
    out: dict[str, Any] = {
        "symbol": sym, "as_of": _day(df.index[-1]), "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "errors": [], "performance": performance(df), "statistics": stock.stats_of(df["close"]),
        "derivatives": None, "market": None, "setups": None, "horizons": None, "concepts": None, "pack": None,
        "sources": [f"{sym.partition(':')[0].title()} public klines: daily bars, closed bars only"],
    }
    for name, fn in (("derivatives", lambda: derivatives(df)), ("market", lambda: market(df)),
                     ("setups", lambda: setups(sym, df, now, grades)), ("horizons", lambda: horizons(sym, df))):
        try:
            out[name] = fn()
        except Exception as e:  # noqa: BLE001 - one section; the page stands without it
            out["errors"].append(f"{name.title()}: {type(e).__name__}: {str(e)[:160]}")
    if out["setups"] is None:
        out["setups"] = {"min_grade": "C", "strategies": [], "plans": [], "retired": 0, "note": ""}
    try:
        fired = {s["spec"] for s in out["setups"]["strategies"] if s["fired"]}
        out["concepts"] = concepts.table(df if len(df) >= 60 else None, "crypto", fired, grades)
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"Concepts: {type(e).__name__}: {str(e)[:160]}")
    if out["derivatives"]:
        out["sources"].append("Binance USDT-M futures public data: funding rate, premium index, taker-buy volume")
    if pack_wait:
        try:
            out["pack"] = pack_wait.result()
            out["sources"] += out["pack"].get("sources") or []
        except Exception as e:  # noqa: BLE001 - the page still shows the bars' sections without the pack
            out["errors"].append(f"Research pack: {type(e).__name__}: {str(e)[:160]}")
    out["summary"] = summary(out)
    return sanitize(out)


def path_for(symbol: str) -> Path:
    return OUT / f"{key_of(symbol).replace(':', '-')}.json"


def write(symbol: str) -> Path:
    b = build(symbol)
    p = path_for(symbol)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    return p


def saved(symbol: str) -> dict[str, Any] | None:
    p = path_for(symbol)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
