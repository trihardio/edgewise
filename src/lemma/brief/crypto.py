"""Crypto brief: is Bitcoin bull or bear, and are alts, from a confluence of rule checks (D-124), and what the next
hours may do (brief/crypto_hourly.py). No AI. A new one is made after every 1h close: crypto never closes.

The checks are causal functions over a WHOLE history (`btc_checks`, `alt_checks`, `group_votes`, `verdict`). The live
brief reads the last row; scripts/research/crypto_brief_check.py runs the same functions over every past day and
measures what came next, so the brief and its evidence share one piece of code. Thresholds: config/crypto_brief.yaml.

A check votes bull (+1), bear (-1), neutral (0) or null (NaN: no data, never counted as neutral). A group's vote is
the sign of (bull checks - bear checks), null when every check in it is null. Verdict: net = bull groups - bear groups;
2 or more bull, -2 or less bear, else mixed; fewer than 3 groups voting = no verdict.

Causality: a day's row uses only that day's closed bars (the running candle only when live=True, and then only for the
price checks). The weekly check uses closed weeks only (a week closes with its Sunday), the swing structure and the
volume check use closed days only, and a swing counts 5 bars after it formed.

build(live)  one brief, saved to data/crypto-briefs/<key>.json.
             live=True, the hourly one: everything up to the last 1h close (today's daily candle is built from the 1h
             candles closed so far), plus the forecast. Its key is that close, YYYY-MM-DDTHHMM in Kuala Lumpur time, so
             making it again in the same hour replaces it. The forecast first logged for an hour is never changed.
             live=False, the daily record: closed daily candles only, no forecast. Its key is the UTC date the last one
             closed into. "Since" dates and the verdict recorded on bot trades use only these, as measured.
latest / load / keys   read the saved briefs, newest 1h or daily close first.   start()   a daemon thread that makes both
when they are due and drops hourly ones after `keep_hours`.
Set LEMMA_NO_SCHEDULER=1 to turn the thread off.
"""

from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yaml

from lemma.brief import crypto_daily, crypto_hourly
from lemma.core.jsonsafe import sanitize
from lemma.data import market
from lemma.ta import structure

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "config" / "crypto_brief.yaml"
DIR = ROOT / "data" / "crypto-briefs"
KL = ZoneInfo("Asia/Kuala_Lumpur")
FNG_URL = "https://api.alternative.me/fng/?limit={n}&format=json"
KEY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{4})?$")
log = logging.getLogger("lemma.crypto_brief")
_lock = threading.RLock()
_started = False

BTC_GROUPS = [("trend", "Trend", ["ma200", "ma50_200", "weekly"]), ("structure", "Structure", ["structure"]),
              ("momentum", "Momentum", ["momentum"]), ("volume", "Volume", ["volume"]),
              ("positioning", "Positioning (contrarian)", ["funding"]),
              ("sentiment", "Sentiment (contrarian)", ["fng"])]
ALT_GROUPS = [("trend", "Trend", ["trend50", "trend200"]), ("breadth", "Breadth", ["breadth"]),
              ("momentum", "Momentum", ["mom30"]), ("versus", "Versus Bitcoin", ["beat", "ratio50", "ethbtc"]),
              ("bitcoin", "Bitcoin", ["btc"])]


def config() -> dict[str, Any]:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


# ── checks: causal, vectorised over the whole history ───────────────────────────────────────────────────────────
def _frame(vote: pd.Series, *nums: pd.Series) -> pd.DataFrame:
    """One check over time: `vote` (+1, -1, 0, NaN) and the figures n1.. its text shows."""
    return pd.DataFrame({"vote": vote, **{f"n{i}": n for i, n in enumerate(nums, 1)}})


def _sign(x: pd.Series) -> pd.Series:
    return pd.Series(np.sign(x), index=x.index)


def _band(x: pd.Series, up: float, down: float, up_is_bull: bool = True, inclusive: bool = False) -> pd.Series:
    """+1 above `up`, -1 below `down`, else 0 (NaN stays NaN). `up_is_bull=False` flips the sign (a contrarian check)."""
    hi, lo = (x >= up, x <= down) if inclusive else (x > up, x < down)
    v = pd.Series(np.where(hi, 1.0, np.where(lo, -1.0, 0.0)), index=x.index).where(x.notna())
    return v if up_is_bull else -v


def _daily_mean(s: pd.Series, idx: pd.DatetimeIndex, days: int) -> pd.Series:
    """Mean of the settlements per UTC day, then a `days`-day rolling mean (every day needed), on `idx`."""
    d = s.groupby(s.index.floor("D")).mean()
    full = d.reindex(pd.date_range(d.index.min(), d.index.max(), freq="D"))
    return full.rolling(days, min_periods=days).mean().reindex(idx)


def btc_checks(daily: pd.DataFrame, funding: pd.Series | None = None, fng: pd.Series | None = None,
               closed: pd.DataFrame | None = None, t: dict[str, float] | None = None) -> dict[str, pd.DataFrame]:
    """Bitcoin's checks for every day of `daily` (UTC daily bars: open high low close volume).
    `closed`: the same bars without a running candle; weekly, structure and volume use it and their last vote is carried
    onto the running day. `funding`: settlement rate (a fraction, per 8 h) indexed by time. `fng`: index value by UTC day.
    A missing source gives a check of NaN votes."""
    t = t or config()["thresholds"]
    closed = daily if closed is None else closed
    idx, c, nan = daily.index, daily["close"], pd.Series(np.nan, index=daily.index)
    out: dict[str, pd.DataFrame] = {}
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    out["ma200"] = _frame(_sign(c - s200), c, s200)
    out["ma50_200"] = _frame(_sign(s50 - s200), s50, s200)

    # last closed weekly close vs the 20-week simple and 21-week exponential average; weeks end on Sunday (UTC)
    wk = closed["close"].resample("W-SUN", label="right", closed="right").last().dropna()
    wk = wk[wk.index <= closed.index[-1]]
    sma20, ema21 = wk.rolling(20).mean(), wk.ewm(span=21, adjust=False, min_periods=21).mean()
    hi, lo = pd.concat([sma20, ema21], axis=1).max(axis=1, skipna=False), pd.concat([sma20, ema21], axis=1).min(axis=1, skipna=False)
    wv = pd.Series(np.where(wk > hi, 1.0, np.where(wk < lo, -1.0, 0.0)), index=wk.index).where(hi.notna())
    out["weekly"] = _frame(wv, wk, sma20, ema21).reindex(idx, method="ffill")

    # the last two confirmed swing highs and lows (a pivot is known `n` bars after it formed)
    n = int(t["swing_bars"])
    ph = structure._pivots(closed["high"], n, "high").dropna()
    pl = structure._pivots(closed["low"], n, "low").dropna()
    h1, h0 = (p.reindex(closed.index).ffill() for p in (ph, ph.shift(1)))
    l1, l0 = (p.reindex(closed.index).ffill() for p in (pl, pl.shift(1)))
    sv = pd.Series(np.where((h1 > h0) & (l1 > l0), 1.0, np.where((h1 < h0) & (l1 < l0), -1.0, 0.0)), index=closed.index)
    sv = sv.where(h1.notna() & h0.notna() & l1.notna() & l0.notna())
    out["structure"] = _frame(sv, h0, h1, l0, l1).reindex(idx, method="ffill")

    ret = (c / c.shift(30) - 1) * 100
    out["momentum"] = _frame(_band(ret, t["momentum_pct"], -t["momentum_pct"]), ret)

    obv = (np.sign(closed["close"].diff()).fillna(0) * closed["volume"]).cumsum()
    oavg = obv.rolling(20).mean()
    out["volume"] = _frame(_sign(obv - oavg), obv, oavg).reindex(idx, method="ffill")

    if funding is not None and len(funding):
        f7 = _daily_mean(funding, idx, 7)
        fv = pd.Series(np.where(f7 > t["funding_bear"], -1.0, np.where(f7 < t["funding_bull"], 1.0, 0.0)), index=idx)
        out["funding"] = _frame(fv.where(f7.notna()), f7)
    else:
        out["funding"] = _frame(nan, nan)
    if fng is not None and len(fng):
        x = fng.reindex(idx)
        out["fng"] = _frame(_band(x, t["fng_bear"], t["fng_bull"], up_is_bull=False, inclusive=True), x)
    else:
        out["fng"] = _frame(nan, nan)
    return out


def basket(closes: pd.DataFrame, member: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """Equal-weight basket: (index starting at 1, daily return). A coin counts on a day only when it is a member that day
    and has both that day's and the previous day's close, so a coin that joins never creates a jump."""
    rets = closes.pct_change(fill_method=None).where(member)
    r = rets.mean(axis=1)
    index = (1 + r.fillna(0)).cumprod().where(r.notna().cummax())
    return index, r


def _share(flag: pd.DataFrame, valid: pd.DataFrame, min_coins: int) -> tuple[pd.Series, pd.Series]:
    """Percent of valid coins where `flag` holds, NaN when fewer than `min_coins` are valid; and the valid count."""
    n = valid.sum(axis=1)
    return (100 * (flag & valid).sum(axis=1) / n.where(n >= min_coins)), n


def alt_checks(closes: pd.DataFrame, member: pd.DataFrame, btc_close: pd.Series, btc_vote: pd.Series | None = None,
               t: dict[str, float] | None = None, min_coins: int = 10) -> dict[str, pd.DataFrame]:
    """The alt basket's checks for every day. `closes`: daily closes, one column per coin (USDT pairs, e.g. ETHUSDT);
    `member`: bool frame, True where the coin is in the basket that day; `btc_close`: Bitcoin's close;
    `btc_vote`: the Bitcoin verdict as +1/-1/0/NaN by day (the "Bitcoin" check)."""
    t = t or config()["thresholds"]
    idx = closes.index
    btc = btc_close.reindex(idx)
    index, _ = basket(closes, member)
    out: dict[str, pd.DataFrame] = {}
    for cid, n in (("trend50", 50), ("trend200", 200)):
        avg = index.rolling(n).mean()
        out[cid] = _frame(_sign(index - avg), index, avg)

    own = closes.rolling(50).mean()
    valid = member & own.notna() & closes.notna()
    share, n = _share(closes > own, valid, min_coins)
    out["breadth"] = _frame(_band(share, t["breadth_bull"], t["breadth_bear"]), share, n)

    mom = (index / index.shift(30) - 1) * 100
    out["mom30"] = _frame(_band(mom, t["momentum_pct"], -t["momentum_pct"]), mom)

    r30, b30 = closes / closes.shift(30) - 1, btc / btc.shift(30) - 1
    beat, n = _share(r30.gt(b30, axis=0), member & r30.notna().apply(lambda col: col & b30.notna()), min_coins)
    out["beat"] = _frame(_band(beat, t["beat_btc_bull"], t["beat_btc_bear"], inclusive=True), beat, n)

    ratio = index / btc
    ravg = ratio.rolling(50).mean()
    out["ratio50"] = _frame(_sign(ratio - ravg), ratio, ravg)
    if "ETHUSDT" in closes:
        eb = closes["ETHUSDT"] / btc
        eavg = eb.rolling(50).mean()
        out["ethbtc"] = _frame(_sign(eb - eavg), eb, eavg)
    else:
        nan = pd.Series(np.nan, index=idx)
        out["ethbtc"] = _frame(nan, nan, nan)
    bv = btc_vote.reindex(idx) if btc_vote is not None else pd.Series(np.nan, index=idx)
    out["btc"] = _frame(bv, bv)
    return out


# ── groups and verdict ──────────────────────────────────────────────────────────────────────────────────────────
def group_votes(checks: dict[str, pd.DataFrame], groups: list[tuple[str, str, list[str]]]) -> pd.DataFrame:
    """One column per group: sign of (bull checks - bear checks); NaN when every check in the group is null."""
    out = {}
    for gid, _, ids in groups:
        v = pd.concat([checks[i]["vote"] for i in ids], axis=1)
        out[gid] = _sign(v.fillna(0).sum(axis=1)).where(v.notna().any(axis=1))
    return pd.DataFrame(out)


def verdict(gv: pd.DataFrame, v: dict[str, int] | None = None) -> pd.DataFrame:
    """Per day: verdict ('bull' | 'bear' | 'mixed' | None), lean (mixed only: 'bull' | 'bear' | None), net, groups_voting."""
    v = v or config()["verdict"]
    voting = gv.notna().sum(axis=1)
    net = (gv == 1).sum(axis=1) - (gv == -1).sum(axis=1)
    ver = np.where(voting < v["min_groups"], None, np.where(net >= v["bull_net"], "bull", np.where(net <= v["bear_net"], "bear", "mixed")))
    ver = pd.Series(ver, index=gv.index, dtype=object)
    lean = pd.Series(np.where(ver == "mixed", np.where(net > 0, "bull", np.where(net < 0, "bear", None)), None), index=gv.index, dtype=object)
    return pd.DataFrame({"verdict": ver, "lean": lean, "net": net.astype(int), "groups_voting": voting.astype(int)})


def verdict_vote(ver: pd.Series) -> pd.Series:
    """A verdict series as a vote: bull +1, bear -1, mixed 0, none NaN."""
    return ver.map({"bull": 1.0, "bear": -1.0, "mixed": 0.0}).astype(float)


# ── text for one day ────────────────────────────────────────────────────────────────────────────────────────────
def _pct(a: float, b: float) -> float:
    return (a / b - 1) * 100


def _spec(t: dict[str, float]) -> dict[str, dict[str, Any]]:
    """id -> label, how the figures read, why, and (for a level the market can cross) what would flip the vote."""
    def w(bull: str, bear: str, neutral: str = "") -> dict[int, str]:
        return {1: bull, -1: bear, 0: neutral}

    return {
        "ma200": {"label": "Price vs 200-day average", "value": lambda r: f"{r['n1']:,.0f} vs {r['n2']:,.0f}",
                  "why": w("Price is above its 200-day average.", "Price is below its 200-day average.", "Price sits on its 200-day average."),
                  "flip": lambda r, v: f"A daily close {'below' if v > 0 else 'above'} {r['n2']:,.0f} (200-day average)"},
        "ma50_200": {"label": "50-day vs 200-day average", "value": lambda r: f"{r['n1']:,.0f} vs {r['n2']:,.0f}",
                     "why": w("The 50-day average is above the 200-day average.", "The 50-day average is below the 200-day average.", "The two averages are equal."),
                     "flip": lambda r, v: f"The 50-day average crossing {'below' if v > 0 else 'above'} the 200-day ({r['n1']:,.0f} vs {r['n2']:,.0f})"},
        "weekly": {"label": "Weekly close vs 20-week and 21-week averages",
                   "value": lambda r: f"{r['n1']:,.0f} vs {r['n2']:,.0f} (20-week), {r['n3']:,.0f} (21-week EMA)",
                   "why": w("The last weekly close is above both averages.", "The last weekly close is below both averages.", "The last weekly close is between the two averages."),
                   "flip": lambda r, v: (f"A weekly close below {max(r['n2'], r['n3']):,.0f} (20-week and 21-week averages)" if v > 0
                                         else f"A weekly close above {min(r['n2'], r['n3']):,.0f} (20-week and 21-week averages)")},
        "structure": {"label": "Daily swing structure",
                      "value": lambda r: f"highs {r['n1']:,.0f} to {r['n2']:,.0f}, lows {r['n3']:,.0f} to {r['n4']:,.0f}",
                      "why": w("Higher high and higher low.", "Lower high and lower low.", "Highs and lows disagree."),
                      "flip": lambda r, v: (f"A daily close below {r['n4']:,.0f} (last swing low)" if v > 0
                                            else f"A daily close above {r['n2']:,.0f} (last swing high)")},
        "momentum": {"label": "30-day return", "value": lambda r: f"{r['n1']:+.1f}% in 30 days",
                     "why": w(f"Up more than {t['momentum_pct']:g}% in 30 days.", f"Down more than {t['momentum_pct']:g}% in 30 days.", f"Within {t['momentum_pct']:g}% of flat over 30 days.")},
        "volume": {"label": "On-balance volume vs its 20-day average", "value": lambda r: f"{r['n1']:,.0f} vs {r['n2']:,.0f}",
                   "why": w("Volume flows are above their 20-day average: buying pressure.", "Volume flows are below their 20-day average: selling pressure.", "Volume flows equal their average.")},
        "funding": {"label": "Perp funding, 7-day average per 8 hours", "value": lambda r: f"{r['n1'] * 100:.4f}%",
                    "why": w("Funding is negative: shorts are crowded.", f"Funding is above {t['funding_bear'] * 100:.2f}%: longs are crowded.", "Funding is normal.")},
        "fng": {"label": "Fear & Greed (alternative.me)", "value": lambda r: f"{r['n1']:.0f} of 100",
                "why": w(f"Extreme fear (at or under {t['fng_bull']:g}): contrarian bullish.", f"Extreme greed (at or over {t['fng_bear']:g}): contrarian bearish.", "Neither extreme fear nor extreme greed.")},
        "trend50": {"label": "Basket vs its 50-day average", "value": lambda r: f"{_pct(r['n1'], r['n2']):+.1f}% from it",
                    "why": w("The alt basket is above its 50-day average.", "The alt basket is below its 50-day average.", "The basket sits on its average."),
                    "flip": lambda r, v: f"The alt basket {'falling' if v > 0 else 'rising'} {abs(_pct(r['n1'], r['n2'])):.1f}% (to its 50-day average)"},
        "trend200": {"label": "Basket vs its 200-day average", "value": lambda r: f"{_pct(r['n1'], r['n2']):+.1f}% from it",
                     "why": w("The alt basket is above its 200-day average.", "The alt basket is below its 200-day average.", "The basket sits on its average."),
                     "flip": lambda r, v: f"The alt basket {'falling' if v > 0 else 'rising'} {abs(_pct(r['n1'], r['n2'])):.1f}% (to its 200-day average)"},
        "breadth": {"label": "Coins above their 50-day average", "value": lambda r: f"{r['n1']:.0f}% of {r['n2']:.0f} coins",
                    "why": w(f"More than {t['breadth_bull']:g}% of coins are above their 50-day average.", f"Fewer than {t['breadth_bear']:g}% of coins are above their 50-day average.", f"Between {t['breadth_bear']:g}% and {t['breadth_bull']:g}% of coins are above their 50-day average."),
                    "flip": lambda r, v: (f"Breadth falling from {r['n1']:.0f}% to {t['breadth_bull']:g}% or less" if v > 0
                                          else f"Breadth rising from {r['n1']:.0f}% to {t['breadth_bear']:g}% or more")},
        "mom30": {"label": "Basket 30-day return", "value": lambda r: f"{r['n1']:+.1f}% in 30 days",
                  "why": w(f"Up more than {t['momentum_pct']:g}% in 30 days.", f"Down more than {t['momentum_pct']:g}% in 30 days.", f"Within {t['momentum_pct']:g}% of flat over 30 days.")},
        "beat": {"label": "Coins beating Bitcoin over 30 days", "value": lambda r: f"{r['n1']:.0f}% of {r['n2']:.0f} coins",
                 "why": w(f"{t['beat_btc_bull']:g}% or more of coins beat Bitcoin.", f"{t['beat_btc_bear']:g}% or fewer coins beat Bitcoin.", "Some coins beat Bitcoin, most do not.")},
        "ratio50": {"label": "Basket / Bitcoin vs its 50-day average (free stand-in for BTC dominance)",
                    "value": lambda r: f"{_pct(r['n1'], r['n2']):+.1f}% from it",
                    "why": w("Alts are gaining on Bitcoin (dominance falling).", "Alts are losing to Bitcoin (dominance rising).", "Alts and Bitcoin move together.")},
        "ethbtc": {"label": "ETH/BTC vs its 50-day average", "value": lambda r: f"{_pct(r['n1'], r['n2']):+.1f}% from it",
                   "why": w("Ether is gaining on Bitcoin.", "Ether is losing to Bitcoin.", "Ether and Bitcoin move together.")},
        "btc": {"label": "Bitcoin verdict", "value": lambda r: {1: "bull", -1: "bear", 0: "mixed"}[int(r["n1"])],
                "why": w("Bitcoin reads bull.", "Bitcoin reads bear.", "Bitcoin reads mixed.")},
    }


def _vstr(v: float) -> str | None:
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else {1: "bull", -1: "bear", 0: "neutral"}[int(v)]


def _describe(checks: dict[str, pd.DataFrame], groups: list[tuple[str, str, list[str]]], gv: pd.DataFrame,
              ver: pd.Series, day: pd.Timestamp, t: dict[str, float], reasons: dict[str, str]) -> dict[str, Any]:
    """The groups, the checks against the verdict and what would flip it, for the row `day`."""
    spec, rows, out_groups = _spec(t), {}, []
    for gid, label, ids in groups:
        cks = []
        for cid in ids:
            r = checks[cid].loc[day]
            v = r["vote"]
            s = spec[cid]
            if np.isnan(v):
                cks.append({"id": cid, "label": s["label"], "vote": None, "value": "no data",
                            "why": reasons.get(cid, "Not enough history yet.")})
                continue
            rows[cid] = (int(v), r)
            cks.append({"id": cid, "label": s["label"], "vote": _vstr(v), "value": s["value"](r), "why": s["why"][int(v)]})
        out_groups.append({"id": gid, "label": label, "vote": _vstr(gv.loc[day, gid]), "checks": cks})
    direction = {"bull": 1, "bear": -1}.get(ver["verdict"]) or {"bull": 1, "bear": -1}.get(ver["lean"])
    against = [f"{c['label']} ({c['value']}): {c['why']}" for g in out_groups for c in g["checks"]
               if direction and c["vote"] in ("bull", "bear") and (1 if c["vote"] == "bull" else -1) == -direction]
    flips: list[str] = []
    for cid, (v, r) in rows.items():
        if v != 0 and "flip" in spec[cid] and (direction is None or v == direction):
            flips.append(spec[cid]["flip"](r, v))
    return {"groups": out_groups, "against": against, "flips": flips[:5]}


# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _bars(symbol: str, start: str, tf: str = "1d") -> pd.DataFrame:
    return market.load_ohlcv(symbol, tf, start=start)[["open", "high", "low", "close", "volume"]]


def _running(hours: pd.DataFrame, today: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Today's daily candle so far, as one row, from the 1h candles closed by `end` (after 00:00 UTC)."""
    h = hours[(hours.index >= today) & (hours.index < end)]
    if h.empty or h.index[-1] < end - pd.Timedelta(hours=1):
        raise RuntimeError(f"the Bitcoin candle for the hour to {end:%H:%M} UTC is not there yet")
    return pd.DataFrame({"open": h["open"].iloc[0], "high": h["high"].max(), "low": h["low"].min(),
                         "close": h["close"].iloc[-1], "volume": h["volume"].sum()}, index=pd.DatetimeIndex([today]))


def _fetch_funding(days: int) -> pd.Series:
    from lemma.strategies import (
        expr,  # Binance USDT-M funding history, through the shared request budget
    )

    start = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)).strftime("%Y-%m-%d")
    s = expr._funding_rates("BINANCE:BTCUSDT", start, None)
    if s is None or s.empty:
        raise RuntimeError("no funding rates came back from Binance")
    return s


def fng_series(limit: int) -> pd.Series:
    """Fear & Greed by UTC day (limit 0 = all history, since 2018-02-01). Source: alternative.me, free with attribution."""
    req = urllib.request.Request(FNG_URL.format(n=limit), headers={"User-Agent": "lemma/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        body = json.loads(r.read().decode("utf-8"))
    rows = body.get("data") or []
    if not rows:
        raise RuntimeError(f"Fear & Greed returned no rows ({(body.get('metadata') or {}).get('error')})")
    s = pd.Series({pd.Timestamp(int(x["timestamp"]), unit="s", tz="UTC").floor("D"): float(x["value"]) for x in rows})
    return s.sort_index()


def _alt_closes(symbols: list[str], start: str, workers: int, tf: str = "1d") -> tuple[pd.DataFrame, list[str]]:
    def one(sym: str) -> tuple[str, pd.Series | None]:
        try:
            return sym, _bars(sym, start, tf)["close"]
        except Exception:  # noqa: BLE001 - one coin failing must not stop the brief
            return sym, None

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        got = list(ex.map(one, symbols))
    cols = {s.partition(":")[2]: c for s, c in got if c is not None and len(c)}
    failed = [s.partition(":")[2] for s, c in got if c is None or not len(c)]
    return pd.DataFrame(cols).sort_index(), failed


# ── saved briefs ────────────────────────────────────────────────────────────────────────────────────────────────
def _path(key: str) -> Path:
    if not isinstance(key, str) or not KEY_RE.fullmatch(key):
        raise ValueError(f"bad brief key {key!r}")
    return DIR / f"{key}.json"


def save(brief: dict[str, Any]) -> Path:
    """Write a brief atomically (a temp file in the same folder, then a rename)."""
    p = _path(brief["key"])
    DIR.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DIR, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(sanitize(brief), f, allow_nan=False, indent=1)
        os.replace(tmp, p)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return p


def load(key: str) -> dict[str, Any] | None:
    """The saved brief for `key`, None when there is none. The key is checked against a strict pattern first."""
    if not isinstance(key, str) or not KEY_RE.fullmatch(key):
        return None
    try:
        return json.loads(_path(key).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def keys() -> list[dict[str, Any]]:
    """[{key, made_at, live}], the newest close first; on a tie the hourly one, which also has the forecast."""
    rows = []
    for p in DIR.glob("*.json") if DIR.exists() else []:
        b = load(p.stem)
        if b and isinstance(b.get("made_at"), (int, float)):
            rows.append((b.get("as_of") or b["made_at"], bool(b.get("live")),
                         {"key": b.get("key", p.stem), "made_at": b["made_at"], "live": bool(b.get("live"))}))
    return [r for *_, r in sorted(rows, key=lambda x: (-x[0], not x[1]))]


def latest(max_age_h: float | None = None, closed: bool = False) -> dict[str, Any] | None:
    """The newest saved brief; None when there is none or it is older than `max_age_h` hours. `closed`: only the daily
    record, whose verdicts are the ones that were measured."""
    ks = [k for k in keys() if not (closed and k["live"])]
    if not ks:
        return None
    b = load(ks[0]["key"])
    if b is None or (max_age_h is not None and time.time() - b["made_at"] > max_age_h * 3600):
        return None
    return b


def _since(side: str, current: str | None, day: pd.Timestamp) -> str | None:
    """First day of the current verdict in an unbroken run of saved daily briefs ending the day before `day` (`day` itself
    counts as the current verdict); None when yesterday has no saved daily brief or there is no verdict."""
    if current is None:
        return None
    prev = load((day - pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    if prev is None or prev.get("live"):
        return None
    since, d = day.strftime("%Y-%m-%d"), day - pd.Timedelta(days=1)
    while True:
        b = load(d.strftime("%Y-%m-%d"))
        if b is None or b.get("live") or (b.get(side) or {}).get("verdict") != current:
            return since
        since, d = d.strftime("%Y-%m-%d"), d - pd.Timedelta(days=1)


# ── the brief ───────────────────────────────────────────────────────────────────────────────────────────────────
def _word(v: str | None, lean: str | None) -> str:
    if v is None:
        return "not readable (not enough data)"
    return {"bull": "bullish", "bear": "bearish"}.get(v) or ("mixed, leaning " + {"bull": "bullish", "bear": "bearish"}[lean] if lean else "mixed")


def _empty_side() -> dict[str, Any]:
    return {"verdict": None, "lean": None, "net": 0, "groups_voting": 0, "price": None, "change_30d_pct": None,
            "groups": [], "against": [], "flips": [], "since": None, "evidence": None}


def _make(live: bool, now: float) -> dict[str, Any]:
    cfg, t = config(), config()["thresholds"]
    errors: list[str] = []
    end = pd.Timestamp(now, unit="s", tz="UTC").floor("h")  # the last 1h close
    today = end.normalize()
    start = (today - pd.Timedelta(days=cfg["btc"]["history_days"])).strftime("%Y-%m-%d")
    raw = _bars(cfg["btc"]["symbol"], start)
    closed = raw[raw.index < today]
    if closed.empty:
        raise RuntimeError("no closed Bitcoin daily bars")
    if closed.index[-1] < today - pd.Timedelta(days=1):
        errors.append(f"Bitcoin bars end {closed.index[-1]:%Y-%m-%d}, a day or more behind")
    part_day = live and end > today
    daily = closed
    if part_day:
        daily = pd.concat([closed, _running(_bars(cfg["btc"]["symbol"], f"{today:%Y-%m-%d}", "1h"), today, end)])
    day = daily.index[-1]
    sources = ["Binance spot daily candles (api.binance.com)"]
    reasons: dict[str, str] = {}

    try:
        funding = _fetch_funding(int(cfg["btc"]["funding_days"]))
        sources.append("Binance USDT-M perpetual funding rate (fapi.binance.com)")
    except Exception as e:  # noqa: BLE001
        funding, reasons["funding"] = None, f"Funding data unavailable: {e}"
        errors.append(f"funding: {e}")
    try:
        fng = fng_series(5)
        sources.append("Fear & Greed Index, alternative.me (https://alternative.me/crypto/fear-and-greed-index/)")
    except Exception as e:  # noqa: BLE001
        fng, reasons["fng"] = None, f"Fear & Greed data unavailable: {e}"
        errors.append(f"fear & greed: {e}")

    bc = btc_checks(daily, funding, fng, closed=closed, t=t)
    bg = group_votes(bc, BTC_GROUPS)
    bv = verdict(bg, cfg["verdict"])

    # alts
    alts: dict[str, Any] = _empty_side()
    try:
        from lemma.data import crypto_universe

        coins = [r["symbol"] for r in crypto_universe.top(cfg["alts"]["top_n"] + 1) if r["base"] != "BTC"][:cfg["alts"]["top_n"]]
        a_start = (today - pd.Timedelta(days=cfg["alts"]["history_days"])).strftime("%Y-%m-%d")
        closes, failed = _alt_closes(coins, a_start, cfg["alts"]["workers"])
        if failed:
            errors.append(f"alts: no candles for {len(failed)} of {len(coins)} coins ({', '.join(failed[:8])}{'...' if len(failed) > 8 else ''})")
        closes = closes[closes.index < today]
        if part_day:  # each coin's price at the same 1h close as Bitcoin's
            hours, _ = _alt_closes([c for c in coins if c.partition(":")[2] in closes.columns], f"{today:%Y-%m-%d}",
                                   cfg["alts"]["workers"], "1h")
            row = hours.reindex(index=[end - pd.Timedelta(hours=1)], columns=closes.columns)
            if row.iloc[0].notna().sum() < cfg["alts"]["min_coins"]:
                raise RuntimeError(f"too few coins have the candle for the hour to {end:%H:%M} UTC")
            closes = pd.concat([closes, row.set_axis([today])])
        closes = closes.reindex(pd.date_range(closes.index.min(), daily.index[-1], freq="D"))
        if len(closes.columns) < cfg["alts"]["min_coins"]:
            raise RuntimeError(f"only {len(closes.columns)} coins had candles")
        member = closes.notna()
        a_idx = closes.index
        bvote = verdict_vote(bv["verdict"]).reindex(a_idx)
        ac = alt_checks(closes, member, daily["close"], bvote, t, cfg["alts"]["min_coins"])
        ag = group_votes(ac, ALT_GROUPS)
        av = verdict(ag, cfg["verdict"])
        adesc = _describe(ac, ALT_GROUPS, ag, av.loc[day], day, t, reasons)
        alts = {**_empty_side(), **adesc, "verdict": av.loc[day, "verdict"], "lean": av.loc[day, "lean"],
                "net": int(av.loc[day, "net"]), "groups_voting": int(av.loc[day, "groups_voting"]),
                "change_30d_pct": float(ac["mom30"].loc[day, "n1"])}
        sources.append(f"Binance spot daily candles for the {len(closes.columns)} most traded coins except Bitcoin (equal-weight basket)")
    except Exception as e:  # noqa: BLE001
        errors.append(f"alts: {e}")

    bdesc = _describe(bc, BTC_GROUPS, bg, bv.loc[day], day, t, reasons)
    btc = {**_empty_side(), **bdesc, "verdict": bv.loc[day, "verdict"], "lean": bv.loc[day, "lean"],
           "net": int(bv.loc[day, "net"]), "groups_voting": int(bv.loc[day, "groups_voting"]),
           "price": float(daily["close"].iloc[-1]), "change_30d_pct": float(bc["momentum"].loc[day, "n1"])}

    forecast = daily_forecast = None
    if live:
        try:
            forecast = crypto_hourly.forecast(now)
            errors += forecast.pop("errors")
            sources.append("Hourly forecast: Binance USDT-M futures 1h and 15m candles, funding, premium index, open interest "
                           "and long/short ratio (fapi.binance.com)")
        except Exception as e:
            log.exception("crypto hourly forecast failed")
            errors.append(f"hourly forecast: {e}")
        try:  # the next UTC daily candle: made once after 00:00 UTC and logged, read from the log by the later hours
            daily_forecast = crypto_daily.forecast(now)
            errors += daily_forecast.pop("errors")
            sources.append("Next-day forecast: Binance USDT-M futures candles and statistics, DefiLlama stablecoin supply, "
                           "Yahoo closes of the last US session, Fear & Greed")
        except Exception as e:
            log.exception("crypto daily forecast failed")
            errors.append(f"daily forecast: {e}")

    key = hour_key(now) if live else daily_key(now)
    ev = cfg.get("evidence") or {}
    for name, side in (("btc", btc), ("alts", alts)):
        side["since"] = _since(name, side["verdict"], today)
        side["evidence"] = ev.get(name) or None
    return {"key": key, "made_at": float(now), "as_of": (end if live else today).timestamp(), "forecast": forecast, "forecast_daily": daily_forecast, "bar": f"{closed.index[-1]:%Y-%m-%d}", "live": bool(live),
            "headline": f"Bitcoin is {_word(btc['verdict'], btc['lean'])} and alts are {_word(alts['verdict'], alts['lean'])}.",
            "btc": btc, "alts": alts, "sources": sources, "errors": errors}


def daily_key(now: float) -> str:
    """The key of the day's brief: the UTC date the last closed daily candle closed into (the Kuala Lumpur date from 08:00)."""
    return datetime.fromtimestamp(now, UTC).strftime("%Y-%m-%d")


def hour_key(now: float) -> str:
    """The key of the hourly brief: the last 1h close in Kuala Lumpur time."""
    return pd.Timestamp(now, unit="s", tz="UTC").floor("h").tz_convert(KL).strftime("%Y-%m-%dT%H%M")


def build(live: bool = False, now: float | None = None) -> dict[str, Any]:
    """Work out a brief, save it and return it: the hourly one up to the last 1h close (live=True), or the daily record
    from closed daily candles only."""
    now = time.time() if now is None else now
    with _lock:
        brief = sanitize(_make(live, now))
        save(brief)
        return brief


# ── scheduler ───────────────────────────────────────────────────────────────────────────────────────────────────
def due(now: float | None = None) -> bool:
    """True from 00:05 UTC while the day's record is not on disk."""
    now = time.time() if now is None else now
    s = config()["schedule"]
    t = datetime.fromtimestamp(now, UTC)
    return (t.hour, t.minute) >= (s["utc_hour"], s["utc_minute"]) and not _path(daily_key(now)).exists()


def hour_due(now: float | None = None) -> bool:
    """True from a minute after each 1h close while that hour's brief is not on disk."""
    now = time.time() if now is None else now
    return datetime.fromtimestamp(now, UTC).minute >= config()["schedule"]["hour_minute"] and not _path(hour_key(now)).exists()


def tick(now: float | None = None) -> str:
    """One scheduler step: 'built', 'idle' (nothing due) or 'failed' (a build raised; the loop tries again later). One
    failing does not hold back the other."""
    now = time.time() if now is None else now
    done = []
    with _lock:
        for live, is_due in ((False, due), (True, hour_due)):
            if not is_due(now):
                continue
            try:
                build(live, now)
                done.append("built")
            except Exception:
                log.exception("crypto brief failed (%s)", "hourly" if live else "daily")
                done.append("failed")
        if "built" in done:
            _prune(now)
    return "failed" if "failed" in done else "built" if done else "idle"


def _prune(now: float) -> None:
    """Drop hourly briefs older than `keep_hours`. Daily records and the older on-request briefs (not on the hour) stay."""
    for r in keys():
        if r["live"] and re.fullmatch(r".*T\d{2}00", r["key"]) and now - r["made_at"] > config()["schedule"]["keep_hours"] * 3600:
            _path(r["key"]).unlink(missing_ok=True)


def _loop() -> None:
    while True:
        try:
            state = tick()
        except Exception:  # its settings could not be read (three times so far: too many open files): the thread must not end
            log.exception("crypto brief look failed")
            time.sleep(60)
            continue
        time.sleep(config()["schedule"]["retry_minutes"] * 60 if state == "failed" else 30)


def start() -> None:
    global _started
    if _started or os.environ.get("LEMMA_NO_SCHEDULER"):
        return
    _started = True
    threading.Thread(target=_loop, name="crypto-brief", daemon=True).start()
