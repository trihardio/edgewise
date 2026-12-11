"""The IDX end-of-day brief, modelled on CreepyStocks' daily deck (CS MTTV, 31 Aug 2026) and rebuilt on free data.

    build(ctx, date)   the whole brief for one session, using only what was known at 16:30 Jakarta that day
    write(date)        build() saved to data/briefs/<date>.json (the app and the vault note read that file)

Sections, in the deck's order: the composite's day and levels, the next-session range and what the US close will
change, outside markets, breadth (the deck's foreign-flow page needs paid data, so breadth stands in), stock pages
(levels, flow label, view, strategy, chart drawings), intraday and swing picks with full plans, and the priority and
risk map. Every rule that picks or ranks is plain arithmetic on closed bars, so backtest.py can replay any past day
with the same code. Nothing here places an order.

What the backtest found (June 2022 to May 2025, see vault/40-Backtests): no pick rule beat IDX costs, so the picks
are a ranked watchlist with their measured odds, never a claim of an edge. The status block says so in every brief.
"""

from __future__ import annotations

import json
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.brief import data, signals
from edgewise.core.jsonsafe import sanitize
from edgewise.data.market import ROOT, DataError
from edgewise.quant.vix import HANDLES, handle

BRIEFS = ROOT / "data" / "briefs"
CHART_LAYERS = ("structure", "trend", "patterns")  # structure-map layers a brief chart carries besides its own levels
PIVOT_N = 5  # a swing needs 5 bars on each side, so it is only known 5 sessions later
LOOK = 250  # sessions of history a stock page's levels and text read; its chart carries every bar on disk
NIGHT_BUCKETS = ((-9.0, -0.01, "falls 1% or more"), (-0.01, -0.0025, "falls 0.25% to 1%"),
                 (-0.0025, 0.0025, "ends flat (within 0.25%)"), (0.0025, 0.01, "rises 0.25% to 1%"),
                 (0.01, 9.0, "rises 1% or more"))


def config() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "brief.yaml").read_text(encoding="utf-8")) or {}


def _markets() -> dict[str, Any]:
    return yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8")) or {}


# ── scores: how candidates are ranked (all inputs are that day's closed-bar features) ─────────────
def _z(x: pd.Series) -> pd.Series:
    sd = x.std()
    return (x - x.mean()) / sd if sd and np.isfinite(sd) else x * 0.0


def _col(r: pd.DataFrame, name: str) -> pd.Series:
    """A feature that only exists with the exchange's summaries; all-NaN (no candidates) without them."""
    return r[name] if name in r else pd.Series(np.nan, index=r.index)


SCORES: dict[str, Callable[[pd.DataFrame], pd.Series]] = {
    # yesterday's weak closers with money still flowing in: the bounce candidates
    "weak_close_flow": lambda r: _z(-r["clv"]) + _z(r["flow20"]),
    "reversal_flow": lambda r: _z(-r["clv"]) + _z(-r["ret1"]) + _z(r["flow20"]) + _z(-r["atrp"]),
    # the deck's own logic: healthy structure, ranked by flow
    "priority_flow": lambda r: (_z(r["flow"]) + _z(-r["atrp"])).where(r["tier"] == "priority"),
    "breakout_quality": lambda r: (_z(r["hi20"]) + _z(r["rvol"].clip(upper=5)) + _z(r["flow20"])
                                   + _z(-r["atrp"])).where(r["hi20"] > 0),
    "deep_pullback": lambda r: (-r["ret5"]).where(r["ret5"] <= -0.07),
    # names foreigners trade a lot, calm, not in distribution (needs the exchange's summaries)
    "institutional": lambda r: (_z(_col(r, "fpart")) + _z(-r["atrp"])).where(r["tier"] != "defensive"),
    "institutional_dip": lambda r: (_z(_col(r, "fpart")) + _z(-r["atrp"]) + _z(-r["clv"])).where(r["tier"] != "defensive"),
}


@dataclass
class Context:
    """Everything loaded once: bars, features and the outside markets lined up on IDX sessions."""
    p: dict[str, pd.DataFrame]
    f: dict[str, pd.DataFrame]
    dates: pd.DatetimeIndex
    names: dict[str, str]
    index: pd.DataFrame  # the composite's OHLC on `dates` (NaN where Yahoo has no bar)
    outside: dict[str, pd.DataFrame]  # per outside market: close / prev / date known at each session's 16:30
    night: pd.DataFrame  # per session: S&P 500 move between that 16:30 and the next 08:45 (0 when none), and its date
    bands: pd.DataFrame  # next-session range bounds for the composite
    cfg: dict[str, Any]
    idx_cfg: dict[str, Any]
    arrays: dict[str, np.ndarray]

    @classmethod
    def load(cls) -> Context:
        cfg, idx_cfg = config(), _markets()["idx"]
        p = data.panel()
        if "names" in p:  # the exchange's summaries: names and listed shares come with them
            names, shares = p.pop("names")["name"].to_dict(), None
        else:
            uni = pd.DataFrame(data.universe()).set_index("ticker")
            names = uni["name"].to_dict()
            shares = (uni["market_cap"] / p["close"].ffill().iloc[-1]).replace([np.inf, -np.inf], np.nan)
            p["adj"] = p["close"] * 0 + 1.0
            p["raw_close"], p["value"] = p["close"], p["close"] * p["volume"]
        f = signals.features(p, shares)
        u = cfg["universe"]
        f["liquid"] = signals.liquid_mask(p["raw_close"], p["volume"], p["value"], float(u["min_value"]),
                                          float(u["min_price"]))
        dates = p["close"].index
        out = data.outside()
        ix = out[out["symbol"] == data.INDEX].drop_duplicates("date").set_index("date")
        ix.index = pd.DatetimeIndex(ix.index)
        index = ix[["open", "high", "low", "close"]].reindex(dates)
        ipath = data.CACHE / "idx_index.parquet"
        if ipath.exists():  # the exchange's own composite figures win; Yahoo's open stays (the summary has none)
            off = pd.read_parquet(ipath).drop_duplicates("date", keep="last").set_index("date")
            off.index = pd.DatetimeIndex(off.index)
            off = off[["prev", "high", "low", "close"]].apply(pd.to_numeric, errors="coerce").reindex(dates)
            for k in ("high", "low", "close"):
                index[k] = off[k].where(off[k] > 0, index[k])
            index["open"] = index["open"].where(index["open"].notna(), off["prev"])
        t0 = data.decision_time(dates, cfg["decision_time"])
        t1 = data.decision_time(dates, cfg["morning_time"], plus_days=1)
        outside = {}
        for s in data.OUTSIDE:
            if s == data.INDEX:
                continue
            k = data.known_at(out, s, t0)
            k.index = dates
            outside[s] = k
        a, b = data.known_at(out, "^GSPC", t0), data.known_at(out, "^GSPC", t1)
        fresh = b["date"].to_numpy() != a["date"].to_numpy()
        night = pd.DataFrame({"spx": np.where(fresh, (b["close"] / b["prev"] - 1).to_numpy(), 0.0),
                              "date": b["date"].to_numpy(), "fresh": fresh}, index=dates)
        return cls(p=p, f=f, dates=dates, names=names, index=index, outside=outside, night=night,
                   bands=_range_bands(index, cfg["index_range"]), cfg=cfg, idx_cfg=idx_cfg,
                   arrays={k: p[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "volume")}
                   | {"open_known": (p["open_known"] if "open_known" in p else p["open"].notna()).to_numpy(dtype=float)})

    def row(self, date: Any) -> int:
        ts = pd.Timestamp(date)
        if ts not in self.dates:
            raise DataError(f"{ts.date()} is not an IDX session in the cached data.")
        return int(self.dates.get_loc(ts))

    def last_date(self) -> pd.Timestamp:
        ok = self.index["close"].notna()
        return self.dates[ok][-1]

    def bars(self, ticker: str, i: int) -> dict[str, np.ndarray]:
        """One stock's bars on the price basis of session `i`: what traded that day, with earlier and later bars
        rescaled across any split, so tick sizes and price limits are right for a trade decided on `i`."""
        j = self.p["close"].columns.get_loc(ticker)
        k = float(self.p["adj"].iat[i, j]) or 1.0
        return {name: (v[:, j] if name == "open_known" else v[:, j] * k if name == "volume" else v[:, j] / k)
                for name, v in self.arrays.items()}

    def raw_close(self, i: int) -> pd.Series:
        return self.p["close"].iloc[i] / self.p["adj"].iloc[i]


# ── the composite: range forecast and what the US close changes ───────────────────────────────────
def _atr_pct(ix: pd.DataFrame) -> pd.Series:
    prev = ix["close"].shift(1)
    tr = pd.concat([ix["high"] - ix["low"], (ix["high"] - prev).abs(), (ix["low"] - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean() / ix["close"]


def _range_bands(ix: pd.DataFrame, rc: dict[str, Any]) -> pd.DataFrame:
    """For each session: bounds for the NEXT session's low and high, read from the past `lookback` sessions'
    moves scaled by ATR. The pair (yesterday's close, today's range) is the newest one used, so nothing leaks."""
    atrp = _atr_pct(ix)
    lo = ((ix["low"].shift(-1) / ix["close"] - 1) / atrp).shift(1)  # at row t: the move from t-1 into t
    hi = ((ix["high"].shift(-1) / ix["close"] - 1) / atrp).shift(1)
    n, out = int(rc["lookback"]), pd.DataFrame(index=ix.index)
    out["atr_pct"] = atrp
    for b in rc["bands"]:
        q = (1 - float(b)) / 2
        out[f"low{int(b * 100)}"] = ix["close"] * (1 + lo.rolling(n, min_periods=n // 2).quantile(q) * atrp)
        out[f"high{int(b * 100)}"] = ix["close"] * (1 + hi.rolling(n, min_periods=n // 2).quantile(1 - q) * atrp)
    return _conformal(ix, out, rc["bands"])


def _conformal(ix: pd.DataFrame, out: pd.DataFrame, levels: list[float]) -> pd.DataFrame:
    """Round 12 (scripts/research/brief_r12/PREREG.md): each band widened after misses and narrowed after hits so it
    keeps holding its stated share (brief/conformal.py). Row i's correction uses outcomes up to session i only. The
    model's own band stays as `low80_model` / `high80_model`. Measured on 2020-2026 (Yahoo ^JKSE): the quarter-by-quarter
    miss of the stated rate fell from 6.6 to 2.2 points for 6.4% more width."""
    from edgewise.brief import conformal

    cfg, c = conformal.config(), ix["close"]
    t = np.arange(len(ix), dtype=float)
    for b in levels:
        k = int(float(b) * 100)
        got = cfg.get(f"ihsg:ihsg{k}")
        if not got:
            continue
        lo, hi = out[f"low{k}"] / c - 1, out[f"high{k}"] / c - 1
        s = conformal.scores(lo, hi, ix["low"].shift(-1) / c - 1, ix["high"].shift(-1) / c - 1)
        q, _ = conformal.track(t, t + 1, s, got["level"], got["method"], got["param"], got.get("window", 250))
        alo, ahi = conformal.adjust(lo, hi, q)
        out[f"low{k}_model"], out[f"high{k}_model"] = out[f"low{k}"], out[f"high{k}"]
        out[f"low{k}"], out[f"high{k}"] = c * (1 + alo), c * (1 + ahi)
    return out


def morning_table(ctx: Context, i: int) -> list[dict[str, Any]]:
    """How the composite's next session went after each kind of US night, from sessions before `i` only."""
    nxt = (ctx.index["close"].shift(-1) / ctx.index["close"] - 1).iloc[:i]  # outcome known by session i
    spx, fresh = ctx.night["spx"].iloc[:i], ctx.night["fresh"].iloc[:i]
    ok = nxt.notna() & fresh
    rows = []
    for lo, hi, words in NIGHT_BUCKETS:
        m = ok & (spx > lo) & (spx <= hi)
        n = int(m.sum())
        rows.append({"if": f"S&P 500 {words}", "sessions": n,
                     "up_rate": float((nxt[m] > 0).mean()) if n else None,
                     "avg_move_pct": float(100 * nxt[m].mean()) if n else None})
    return rows


# ── levels ────────────────────────────────────────────────────────────────────────────────────────
def pivots(x: np.ndarray, n: int, high: bool) -> list[int]:
    """Indexes of confirmed swing highs (or lows): the extreme of n bars on each side, so the last n bars never count."""
    out = []
    for j in range(n, len(x) - n):
        w = x[j - n:j + n + 1]
        top = np.isfinite(x[j]) and (x[j] == np.nanmax(w) if high else x[j] == np.nanmin(w))
        if top and (not out or j - out[-1] > n):
            out.append(j)
    return out


def levels(h: np.ndarray, lo: np.ndarray, c: np.ndarray, extra: dict[str, float], snap: Callable[[float], float],
           merge_pct: float = 1.5) -> dict[str, Any]:
    """Three supports below and three resistances above the last close: confirmed swings, the 60- and 250-session
    extremes and the named extras (MA20, MA50, average cost). Levels within `merge_pct` become one."""
    last = float(c[-1])
    ph, pl = pivots(h, PIVOT_N, True), pivots(lo, PIVOT_N, False)
    cands: list[tuple[float, str]] = [(float(h[j]), "swing high") for j in ph[-10:]]
    cands += [(float(lo[j]), "swing low") for j in pl[-10:]]
    cands += [(float(np.nanmax(h[-60:])), "60-session high"), (float(np.nanmin(lo[-60:])), "60-session low"),
              (float(np.nanmax(h)), "250-session high"), (float(np.nanmin(lo)), "250-session low")]
    cands += [(float(v), k) for k, v in extra.items() if v is not None and np.isfinite(v)]

    def side(above: bool) -> list[dict[str, Any]]:
        xs = sorted((x for x in cands if (x[0] > last * 1.002 if above else x[0] < last * 0.998)),
                    key=lambda x: abs(x[0] - last))
        kept: list[dict[str, Any]] = []
        for price, why in xs:
            price = snap(price)
            near = next((k for k in kept if abs(k["price"] / price - 1) * 100 < merge_pct), None)
            if near:
                if why not in near["why"]:
                    near["why"].append(why)
                continue
            if (price > last) == above and price > 0:
                kept.append({"price": price, "why": [why]})
            if len(kept) == 3:
                break
        return [{"price": k["price"], "why": " + ".join(k["why"]), "pct": 100 * (k["price"] / last - 1)} for k in kept]

    sup, res = side(False), side(True)
    if len(res) < 3 and ph and pl:  # price is above every past swing: project the last base instead
        base_lo, base_hi = float(np.nanmin(lo[-120:])), float(np.nanmax(h[-120:]))
        for k in (1.272, 1.618, 2.0):
            t = snap(base_lo + k * (base_hi - base_lo))
            if t > last * 1.002 and all(abs(r["price"] / t - 1) * 100 >= merge_pct for r in res) and len(res) < 3:
                res.append({"price": t, "why": f"{k} extension of the 120-session range", "pct": 100 * (t / last - 1)})
        res.sort(key=lambda r: r["price"])
    swing = None
    if sup and res:
        swing = {"low": sup[min(1, len(sup) - 1)]["price"], "high": res[min(1, len(res) - 1)]["price"]}
    return {"supports": sup, "resistances": res, "base_swing": swing,
            "pivot_highs": ph[-6:], "pivot_lows": pl[-6:]}


def flow_label(score: float, fl: dict[str, float]) -> str:
    if not np.isfinite(score):
        return "NEUTRAL"
    return ("BIG ACCUMULATION" if score >= fl["big_accumulation"] else "ACCUMULATION" if score >= fl["accumulation"]
            else "BIG DISTRIBUTION" if score <= fl["big_distribution"] else "DISTRIBUTION" if score <= fl["distribution"]
            else "NEUTRAL")


# ── one session's cross-section ───────────────────────────────────────────────────────────────────
def day_frame(ctx: Context, i: int) -> pd.DataFrame:
    """Liquid stocks on session `i` with their features, flow label and tier."""
    cols = ("ret1", "ret5", "ret20", "clv", "rvol", "d20", "d50", "hi20", "pos60", "atrp", "gap", "body", "flow5",
            "flow20", "value20", "cost_gap")
    r = pd.DataFrame({k: ctx.f[k].iloc[i] for k in cols})
    for k in ("fflow5", "fflow20", "fpart", "ticket", "fnet"):  # only with the exchange's summaries
        if k in ctx.f:
            r[k] = ctx.f[k].iloc[i]
    r["close"] = ctx.raw_close(i)
    r = r[ctx.f["liquid"].iloc[i].fillna(False).astype(bool) & r["close"].notna() & r["atrp"].notna()]
    fl, tc = ctx.cfg["flow_labels"], ctx.cfg["tiers"]
    r["flow"] = 0.6 * r["flow20"] + 0.4 * r["flow5"]
    r["label"] = [flow_label(x, fl) for x in r["flow"]]
    above = (r["d20"] > 0) & (r["d50"] > 0)
    below = (r["d20"] < 0) & (r["d50"] < 0)
    dist = r["label"].isin(["DISTRIBUTION", "BIG DISTRIBUTION"])
    acc = r["label"].isin(["ACCUMULATION", "BIG ACCUMULATION"])
    wild = r["atrp"] * 100 > float(tc["max_atr_pct_priority"])
    ext = r["d20"] * 100 > float(tc["extended_pct"])
    mom = r["ret5"] * 100 >= float(tc["momentum_ret5_pct"])
    r["tier"] = np.select([dist | below, above & acc & ~wild & ~ext, wild | ext | mom],
                          ["defensive", "priority", "speculative"], default="wait")
    return r


def candidates(ctx: Context, r: pd.DataFrame, kind: str, score: str | None = None) -> list[str]:
    pc = ctx.cfg["picks"][kind]
    ok = r[(r["value20"] >= float(pc["min_value"])) & (r["close"] >= float(pc["min_price"]))]
    if ok.empty:
        return []
    s = SCORES[score or pc["score"]](ok).dropna().sort_values(ascending=False)
    return list(s.index[: int(pc["max"])])


def plan(ctx: Context, i: int, ticker: str, kind: str) -> dict[str, Any]:
    """Distances in rupiah, fixed at the close; the entry is the NEXT open, so stop and target move with it."""
    pc, bands = ctx.cfg["picks"][kind], ctx.idx_cfg["tick_size_bands"]
    close = float(ctx.raw_close(i)[ticker])
    atr = float(ctx.f["atrp"][ticker].iloc[i]) * close
    tk = float(signals.tick(close, bands))
    stop_d = max(tk, round(float(pc["stop_atr"]) * atr / tk) * tk)
    want = float(pc["target_atr"]) / float(pc["stop_atr"])  # reward:risk the rule asks for; round the target up to keep it
    tgt_d = float(np.ceil(round(want * stop_d / tk, 9)) * tk)
    return {"kind": kind, "ref": close, "atr": atr, "tick": tk, "stop_dist": stop_d, "target_dist": tgt_d,
            "entry": close, "stop": close - stop_d, "target": close + tgt_d, "rr": tgt_d / stop_d,
            "max_days": int(pc["max_days"])}


def resolve(ctx: Context, i: int, ticker: str, pl: dict[str, Any]) -> dict[str, Any] | None:
    """What the plan did after session `i` (None while the bars are not in yet)."""
    b = ctx.bars(ticker, i)
    if i + 1 >= len(ctx.dates) or not np.isfinite(b["open"][i + 1]):
        return None
    if not b["open_known"][i + 1]:  # neither the exchange nor Yahoo has that session's open: nothing to fill at
        return {"filled": False, "why": "no opening price in the data for that session"}
    bands = ctx.idx_cfg["tick_size_bands"]
    op = float(b["open"][i + 1])

    def grid(x: float, up: bool) -> float:
        tk = float(signals.tick(x, bands))
        return float((np.ceil if up else np.floor)(x / tk) * tk)

    stop = grid(op - pl["stop_dist"], up=False)
    # a plan with take-profit levels is one trade per level: same entry and stop, its own target, weighted by its
    # share of the position (the stop is never moved, so the parts do not depend on each other)
    parts = [(float(t["price"]) - float(pl["entry"]), float(t.get("share") or 0)) for t in pl.get("targets") or []]
    parts = parts if parts and sum(w for _, w in parts) > 0 else [(float(pl["target_dist"]), 1.0)]
    outs = [signals.simulate(b, i, stop, grid(op + d, up=True), int(pl["max_days"]), ctx.idx_cfg) for d, _ in parts]
    if outs[0] is None or not outs[0]["filled"]:  # the nearest level decides whether there was a trade at all
        return outs[0]
    if any(o is None for o in outs):
        return None  # a later part is still open
    live = [(o, w) for o, (_, w) in zip(outs, parts, strict=True) if o["filled"]]
    wsum = sum(w for _, w in live)
    last = live[-1][0]
    return {"filled": True, "entry": last["entry"], "exit": sum(o["exit"] * w for o, w in live) / wsum,
            "days": max(o["days"] for o, _ in live), "why": last["why"] if len(live) == 1 else
            "/".join(o["why"] for o, _ in live), "ret": sum(o["ret"] * w for o, w in live) / wsum,
            "r": sum(o["r"] * w for o, w in live) / wsum}


# ── stock pages ───────────────────────────────────────────────────────────────────────────────────
def _px(v: float | None) -> str:
    if v is None or not np.isfinite(v):
        return "n/a"
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"


def _chart(df: pd.DataFrame) -> dict[str, Any]:
    """One chart's payload from every bar on disk (open, high, low, close and volume when known; index = session):
    candles, MA20 / MA50 / MA200 bar for bar, and the structure map's drawings (swings and breaks, trend lines,
    patterns: research/structure_map.py), each tagged with its layer."""
    from edgewise.research import structure_map  # late: it imports this package's drawings

    df = df.dropna(subset=["high", "low", "close"])
    df = df.assign(open=df["open"].where(np.isfinite(df["open"]), df["close"]))  # the exchange's index summary has no open
    sm = structure_map.compute(df, len(df))
    vol = df["volume"].to_numpy(float) if "volume" in df else None
    candles = [{"t": int(t.timestamp()), "o": float(x.open), "h": float(x.high), "l": float(x.low), "c": float(x.close)}
               | ({} if vol is None else {"v": float(vol[k])})
               for k, (t, x) in enumerate(zip(df.index, df.itertuples(), strict=True))]
    # without the zigzag path: on a small chart it hides the bars, and the swing names and the XABCD already mark the turns
    return {"candles": candles, "ma20_line": sm["ma"]["20"], "ma50_line": sm["ma"]["50"], "ma200_line": sm["ma"]["200"],
            "drawings": [d for d in sm["drawings"] if d["layer"] in CHART_LAYERS and d["id"] != "swings"]}


def _hourly_chart(df: pd.DataFrame, plan: dict[str, Any], kind: str, bands: list[dict[str, Any]]) -> dict[str, Any]:
    """An intraday pick's chart on the bars its scan read: candles in Jakarta time, its own levels and the position box."""
    from edgewise.brief import drawings

    d = df[["open", "high", "low", "close", "volume"]].copy()
    d.index = d.index.tz_convert("Asia/Jakarta").tz_localize(None)  # the axis prints the stamp as it is: show WIB
    h, lo, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))

    def snap(x: float) -> float:
        t = float(signals.tick(x, bands))
        return round(x / t) * t

    ch = _chart(d)
    lv = levels(h[-LOOK:], lo[-LOOK:], c[-LOOK:], {}, snap)
    for lev in lv["supports"] + lv["resistances"]:  # `levels` names its extremes for daily bars
        for k, v in lev.items():
            if isinstance(v, str):
                lev[k] = v.replace("-session", "-bar")
    tick = float(signals.tick(float(c[-1]), bands))
    times = [x["t"] for x in ch["candles"]]
    ch["drawings"] = [*drawings.for_card(times, h, lo, c, lv, tick), *ch["drawings"],
                      drawings.position(times[-1], plan, tick, kind, step=3600)]
    return {**ch, "tick": tick, "supports": lv["supports"], "resistances": lv["resistances"]}


def card(ctx: Context, i: int, ticker: str, r: pd.DataFrame | None, with_chart: bool = True) -> dict[str, Any]:
    from edgewise.brief import drawings  # late: drawings imports this module's helpers

    b = ctx.bars(ticker, i)
    a = max(0, i + 1 - LOOK)
    o, h, lo, c, v = (b[k][a:i + 1] for k in ("open", "high", "low", "close", "volume"))
    keep = np.isfinite(c)
    o, h, lo, c, v = o[keep], h[keep], lo[keep], c[keep], v[keep]
    dates = ctx.dates[a:i + 1][keep]
    bands = ctx.idx_cfg["tick_size_bands"]

    def snap(x: float) -> float:
        t = float(signals.tick(x, bands))
        return round(x / t) * t

    last, prev = float(c[-1]), float(c[-2])
    ma20, ma50 = float(c[-20:].mean()), float(c[-50:].mean())
    feat = {k: float(ctx.f[k][ticker].iloc[i]) for k in ("rvol", "flow5", "flow20", "cost_gap", "atrp", "d20", "ret5")}
    cost = last / (1 + feat["cost_gap"]) if np.isfinite(feat["cost_gap"]) else None
    lv = levels(h, lo, c, {"MA20": ma20, "MA50": ma50, "average cost": cost}, snap)
    fl = 0.6 * feat["flow20"] + 0.4 * feat["flow5"]
    label = flow_label(fl, ctx.cfg["flow_labels"])
    tier = str(r.loc[ticker, "tier"]) if r is not None and ticker in r.index else "not liquid"
    tc = ctx.cfg["tiers"]
    tags = [label]
    if feat["d20"] * 100 > float(tc["extended_pct"]):
        tags.append("EXTENDED")
    if feat["atrp"] * 100 > float(tc["max_atr_pct_priority"]):
        tags.append("SPECULATIVE")
    s1 = lv["supports"][0]["price"] if lv["supports"] else None
    r1 = lv["resistances"][0]["price"] if lv["resistances"] else None
    r2 = lv["resistances"][1]["price"] if len(lv["resistances"]) > 1 else None
    if last > ma20 and last > ma50:
        view = f"Holding above MA20 {_px(snap(ma20))} and MA50 {_px(snap(ma50))}."
        view += f" A close above {_px(r1)} opens {_px(r2)}." if r1 and r2 else ""
    elif last < ma20 and last < ma50:
        view = f"Below MA20 {_px(snap(ma20))} and MA50 {_px(snap(ma50))}."
        view += f" {_px(s1)} must hold; reclaiming {_px(r1)} is the first repair." if s1 and r1 else ""
    else:
        view = "Between its MA20 and MA50."
        view += f" Needs a close above {_px(r1)}; {_px(s1)} is the line below." if s1 and r1 else ""
    strategy = {
        "priority": f"Accumulate {_px(s1)}-{_px(last)}; add after a close above {_px(r1)}.",
        "speculative": f"Wait for a retest of {_px(s1)}; add only after a close above {_px(r1)}.",
        "wait": f"Wait for a close above {_px(r1)} with volume and better flow.",
        "defensive": f"Don't chase. Wait for {_px(s1)} to hold and flow to improve.",
    }.get(tier, "Not liquid enough for a plan (under the universe's value or price floor).")
    out = {
        "symbol": f"IDX:{ticker}", "ticker": ticker, "name": ctx.names.get(ticker, ""), "close": last,
        "change_pct": 100 * (last / prev - 1), "rvol": feat["rvol"], "ma20": ma20, "ma50": ma50,
        "atr_pct": 100 * feat["atrp"], "flow5": feat["flow5"], "flow20": feat["flow20"], "flow_score": fl,
        "flow_label": label, "tags": tags, "average_cost": cost,
        "cost_gap_pct": 100 * feat["cost_gap"] if np.isfinite(feat["cost_gap"]) else None,
        "tier": tier, "supports": lv["supports"], "resistances": lv["resistances"], "base_swing": lv["base_swing"],
        "view": view, "strategy": strategy,
        "flow_note": (f"Money flow {feat['flow5']:+.2f} over 5 sessions and {feat['flow20']:+.2f} over 20; "
                      f"relative volume {feat['rvol']:.2f}x."),
    }
    if "fnet" in ctx.f:  # foreign net buying, rupiah proxy (shares x close)
        fn = ctx.f["fnet"][ticker]
        out["foreign_net"] = float(fn.iloc[i]) if np.isfinite(fn.iloc[i]) else None
        out["foreign_net_5d"] = float(fn.iloc[max(0, i - 4):i + 1].sum())
        ff = float(ctx.f["fflow5"][ticker].iloc[i])
        if np.isfinite(ff):
            out["flow_note"] += f" Foreign net over 5 sessions: {100 * ff:+.1f}% of value traded."
    if with_chart:
        full = pd.DataFrame({k: b[k][:i + 1] for k in ("open", "high", "low", "close", "volume")},
                            index=pd.DatetimeIndex(ctx.dates[:i + 1]))
        ch = _chart(full)
        out["tick"] = float(signals.tick(last, bands))
        times = [int(pd.Timestamp(d).tz_localize("UTC").timestamp()) for d in dates]
        out.update(ch, drawings=drawings.for_card(times, h, lo, c, lv, out["tick"]) + ch["drawings"])
    return out


# ── the composite's page ──────────────────────────────────────────────────────────────────────────
def index_view(ctx: Context, i: int) -> dict[str, Any]:
    ix = ctx.index.iloc[max(0, i + 1 - LOOK):i + 1].dropna(subset=["close"])
    h, lo, c = (ix[k].to_numpy(dtype=float) for k in ("high", "low", "close"))
    last, prev = float(c[-1]), float(c[-2])
    ma20, ma50 = float(c[-20:].mean()), float(c[-50:].mean())
    lv = levels(h, lo, c, {"MA20": ma20, "MA50": ma50}, lambda x: round(x, 2), merge_pct=0.5)
    bd = ctx.bands.iloc[i]
    hist = (ctx.index["close"].shift(-1) > ctx.index["close"]).iloc[:i][ctx.index["close"].shift(-1).iloc[:i].notna()]
    bias = "Bullish" if last > ma20 and last > ma50 else "Bearish" if last < ma20 and last < ma50 else "Mixed"
    if float(bd["atr_pct"]) * 100 > 1.5:
        bias += ", volatile"
    s, r = lv["supports"], lv["resistances"]
    scen = ""
    if s and len(r) >= 2:
        scen = (f"A close above {r[0]['price']:,.2f} opens {r[1]['price']:,.2f}"
                + (f" and {r[2]['price']:,.2f}" if len(r) > 2 else "") + ". If it fails there, a retest of "
                + (f"{s[0]['price']:,.2f}-{s[1]['price']:,.2f}" if len(s) > 1 else f"{s[0]['price']:,.2f}")
                + " is normal while the first support holds.")
    from edgewise.brief import drawings

    try:  # years before the panel's first session, for the chart only (data.index_history)
        old = data.index_history()
        old = old.loc[old.index < ctx.dates[0], ["open", "high", "low", "close"]]
    except Exception:  # noqa: BLE001 - Yahoo down on the first fetch: the chart keeps the panel's years
        old = None
    ch = _chart(ctx.index.iloc[:i + 1] if old is None or old.empty else pd.concat([old, ctx.index.iloc[:i + 1]]))
    times = [int(pd.Timestamp(d).tz_localize("UTC").timestamp()) for d in ix.index]
    ch["drawings"] = drawings.for_card(times, h, lo, c, {"supports": [], "resistances": []}, 0.01) + ch["drawings"]
    return {
        "name": "IHSG (Jakarta Composite)", "close": last, "change_pct": 100 * (last / prev - 1),
        "high": float(h[-1]), "low": float(lo[-1]), "ma20": ma20, "ma50": ma50, "bias": bias,
        "supports": s, "resistances": r, "scenario": scen, "behaviour": index_behaviour(ctx, i),
        "range_next": {k: (None if not np.isfinite(bd[k]) else float(bd[k])) for k in bd.index if k != "atr_pct"},
        "atr_pct": 100 * float(bd["atr_pct"]) if np.isfinite(bd["atr_pct"]) else None,
        "up_rate_all": float(hist.mean()) if len(hist) else None, "up_rate_sessions": len(hist),
        **ch,
    }


def index_behaviour(ctx: Context, i: int, bars: int = 1000) -> dict[str, Any] | None:
    """How the IHSG's own closes behave (quant/diagnostics.py), and where its volatility sits now. Volatility clusters
    on the IHSG (Ljung-Box on squared returns), so the last 20 sessions say more about the next few than a long-run
    average: `vol_state` compares them with the last year's 20-session readings."""
    from edgewise.quant import diagnostics as dg

    c = ctx.index["close"].iloc[: i + 1].dropna()
    if len(c) < 300:
        return None
    try:
        p = dg.profile(c, bars)
    except ValueError:
        return None
    rv = c.pct_change().rolling(20).std() * np.sqrt(252) * 100
    now, year = float(rv.iloc[-1]), rv.iloc[-250:].dropna()
    rank = float((year < now).mean() * 100) if len(year) else None
    state = None if rank is None else "high" if rank >= 80 else "low" if rank <= 20 else "normal"
    return {"regime": p["regime"], "hurst": p["hurst"], "vr": p["vr"], "returns_autocorr": p["lb_returns"]["structure"],
            "lb_p": p["lb_returns"]["p"], "vol_clusters": p["lb_squared"]["structure"],
            "excess_kurtosis": p["jb"]["excess_kurtosis"], "vol20_pct": now, "vol_rank_pct": rank, "vol_state": state,
            "sessions": p["n"]}


def outside_view(ctx: Context, i: int) -> list[dict[str, Any]]:
    rows = []
    for s, k in ctx.outside.items():
        x = k.iloc[i]
        if not np.isfinite(x["close"]) or not np.isfinite(x["prev"]):
            continue
        rows.append({"symbol": s, "label": data.OUTSIDE[s][0], "close": float(x["close"]),
                     "change_pct": 100 * (float(x["close"]) / float(x["prev"]) - 1),
                     "bar_date": pd.Timestamp(x["date"]).date().isoformat()})
    return rows


VIX_SPIKE = 0.15  # a US session where the VIX closed 15%+ higher


def vix_view(ctx: Context, i: int) -> dict[str, Any] | None:
    """US fear gauge as known at the decision time (the VIX close of the US session before), and how the composite's
    next session went at each VIX handle, from sessions before `i` only (vault note "VIX")."""
    k = ctx.outside.get("^VIX")
    if k is None or not np.isfinite(k["close"].iloc[i]) or not np.isfinite(k["prev"].iloc[i]):
        return None
    v, chg = float(k["close"].iloc[i]), float(k["close"].iloc[i] / k["prev"].iloc[i] - 1)
    nxt = (ctx.index["close"].shift(-1) / ctx.index["close"] - 1).iloc[:i]
    vv, vc = k["close"].iloc[:i], (k["close"] / k["prev"] - 1).iloc[:i]
    ok = nxt.notna() & vv.notna()

    def row(label: str, m: pd.Series) -> dict[str, Any]:
        n = int(m.sum())
        return {"if": label, "sessions": n, "up_rate": float((nxt[m] > 0).mean()) if n else None,
                "avg_move_pct": float(100 * nxt[m].mean()) if n else None,
                "avg_abs_pct": float(100 * nxt[m].abs().mean()) if n else None}

    hv = np.floor(vv)
    rows = [row(name, ok & (hv > lo) & (hv <= hi)) for lo, hi, name, _ in HANDLES]
    lab, mood = handle(v)
    tail = k.iloc[max(0, i - 124):i + 1]
    return {"close": v, "change_pct": 100 * chg, "bar_date": pd.Timestamp(k["date"].iloc[i]).date().isoformat(),
            "handle": lab, "mood": mood, "spike": chg > VIX_SPIKE, "by_handle": rows,
            "after_spike": row(f"VIX up {VIX_SPIKE:.0%}+ in a day", ok & (vc > VIX_SPIKE)), "all": row("All sessions", ok),
            "series": [[d.date().isoformat(), float(c)] for d, c in zip(ctx.dates[max(0, i - 124):i + 1], tail["close"])
                       if np.isfinite(c)]}


def breadth(ctx: Context, i: int, r: pd.DataFrame) -> dict[str, Any]:
    tot = ctx.p["value"].where(ctx.f["liquid"]).sum(axis=1)
    return {"stocks": len(r), "advancers": int((r["ret1"] > 0).sum()), "decliners": int((r["ret1"] < 0).sum()),
            "unchanged": int((r["ret1"] == 0).sum()), "above_ma20_pct": float(100 * (r["d20"] > 0).mean()),
            "above_ma50_pct": float(100 * (r["d50"] > 0).mean()), "value": float(tot.iloc[i]),
            "value_vs_20d": float(tot.iloc[i] / tot.iloc[max(0, i - 19):i + 1].mean()),
            "accumulation": int(r["label"].isin(["ACCUMULATION", "BIG ACCUMULATION"]).sum()),
            "distribution": int(r["label"].isin(["DISTRIBUTION", "BIG DISTRIBUTION"]).sum())}


def foreign_view(ctx: Context, i: int, r: pd.DataFrame) -> dict[str, Any] | None:
    """The deck's foreign-flow page from the exchange's summaries. Rupiah figures are a proxy (shares x close:
    the exchange publishes foreign shares only), within about 10% of the totals news sites quote."""
    if "fbuy" not in ctx.p:
        return None
    raw, fb, fs = ctx.p["raw_close"].iloc[i], ctx.p["fbuy"].iloc[i], ctx.p["fsell"].iloc[i]
    buy, sell = float((fb * raw).sum()), float((fs * raw).sum())
    daily = ctx.f["fnet"].iloc[max(0, i - 19):i + 1].sum(axis=1)
    net = ctx.f["fnet"].iloc[i].reindex(r.index).dropna().sort_values()

    def rows(s: pd.Series) -> list[dict[str, Any]]:
        return [{"ticker": t, "net": float(v)} for t, v in s.items() if v != 0]

    return {"buy": buy, "sell": sell, "net": buy - sell, "net_5d": float(daily.iloc[-5:].sum()),
            "net_20d": float(daily.sum()),
            "history": [{"date": d.date().isoformat(), "net": float(v)} for d, v in daily.items()],
            "top_buy": rows(net.iloc[::-1].iloc[:5][net.iloc[::-1].iloc[:5] > 0]),
            "top_sell": rows(net.iloc[:5][net.iloc[:5] < 0]), "brokers": broker_view(ctx.dates[i])}


def broker_types() -> dict[str, str]:
    """Broker code -> foreign | domestic | bumn, from config/idx_brokers.yaml when that file exists."""
    p = ROOT / "config" / "idx_brokers.yaml"
    if not p.exists():
        return {}
    rows = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    rows = rows.get("brokers", rows) if isinstance(rows, dict) else rows
    if isinstance(rows, dict):
        rows = [{"code": k, **(v if isinstance(v, dict) else {})} for k, v in rows.items()]
    return {str(r.get("code")): str(r["type"]) for r in rows if isinstance(r, dict) and r.get("type")}


def broker_view(day: pd.Timestamp, top: int = 8) -> dict[str, Any] | None:
    """The most active brokers of the session, market-wide, by value traded. The exchange's public file gives one
    total per broker (buys and sells together), so this cannot say who bought and who sold."""
    df = data.brokers()
    if df is None:
        return None
    df = df[(pd.DatetimeIndex(df["date"]) == pd.Timestamp(day)) & (df["value"] > 0)]
    if df.empty:
        return None
    total, types = float(df["value"].sum()), broker_types()
    rows = [{"code": str(r.code), "name": str(r.name), "type": types.get(str(r.code)), "value": float(r.value),
             "share_pct": 100 * float(r.value) / total, "freq": int(r.freq or 0)}
            for r in df.sort_values("value", ascending=False).head(top).itertuples()]
    by_type: dict[str, float] = {}
    for r in df.itertuples():
        k = types.get(str(r.code)) or "unknown"
        by_type[k] = by_type.get(k, 0.0) + 100 * float(r.value) / total
    return {"rows": rows, "firms": len(df), "total": total, "by_type_pct": by_type if types else None,
            "split": False}  # split False: buys and sells are not separated in the source


def headlines(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    from edgewise.data import news

    items: list[dict[str, Any]] = []
    for feed in cfg["headlines"]["feeds"]:
        try:
            req = urllib.request.Request(feed["url"], headers={"User-Agent": "Edgewise"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                got = news.parse_rss(resp.read(), feed["name"])
        except Exception:  # noqa: BLE001, S112 - a feed that is down must not stop the brief
            continue
        items += got[:3]  # a few from each feed, so one busy source cannot crowd out the rest
    items.sort(key=lambda x: -(x.get("published") or 0))
    return [{"title": x["title"], "url": x["url"], "source": x["source"], "published": x.get("published")}
            for x in items[: int(cfg["headlines"]["max"])]]


def scorecard() -> dict[str, Any] | None:
    p = BRIEFS / "backtest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def live_record(ctx: Context) -> dict[str, Any] | None:
    """The forward test: picks from briefs that were written BEFORE the next session opened, scored on the bars that
    came after. A brief rebuilt later for an old date is a replay, not a forecast, and is left out."""
    from edgewise.brief import backtest

    rows: list[dict[str, Any]] = []
    briefs = 0
    for path in sorted(BRIEFS.glob("20*.json")):
        try:
            b = json.loads(path.read_text(encoding="utf-8"))
            day, built = pd.Timestamp(b["date"]), pd.Timestamp(b["built_at"])
        except (ValueError, KeyError):
            continue
        if day not in ctx.dates:
            continue
        i = ctx.row(day)
        if i + 1 < len(ctx.dates):  # the next session's open, 09:00 Jakarta
            nxt = (ctx.dates[i + 1] + pd.Timedelta("09:00:00")).tz_localize("Asia/Jakarta")
            if built >= nxt:
                continue
        briefs += 1
        for kind, saved_picks in (b.get("picks") or {}).items():
            for pk in saved_picks or []:
                if pk["ticker"] not in ctx.p["close"].columns or pk.get("fired") is False:
                    continue  # a setup that had not triggered was never a buy at the next open
                out = resolve(ctx, i, pk["ticker"], pk["plan"])
                rows.append({"date": day, "kind": kind, "ticker": pk["ticker"], "resolved": out is not None,
                             **(out or {"filled": False})})
    if not briefs:
        return None
    df = pd.DataFrame(rows)
    done = df[df["resolved"]] if len(df) else df
    risk = float(yaml.safe_load((ROOT / "config" / "risk.yaml").read_text(encoding="utf-8"))["account"]["risk_per_trade_pct"])
    return {"briefs": briefs, "picks": len(df), "resolved": len(done),
            "by_kind": {k: backtest.trade_stats(done[done["kind"] == k], risk) for k in sorted(set(done["kind"]))}
            if len(done) else {},
            "rows": [{"date": r.date.date().isoformat(), "kind": r.kind, "ticker": r.ticker, "resolved": bool(r.resolved),
                      "filled": bool(r.filled), "why": getattr(r, "why", None) if r.resolved else None,
                      "ret_pct": float(100 * r.ret) if r.resolved and r.filled else None,
                      "r": float(r.r) if r.resolved and r.filled else None}
                     for r in df.tail(40).itertuples()] if len(df) else []}


def _story(ctx: Context, i: int) -> dict[str, Any] | None:
    """brief/story.py for session i. None when the driver history cannot be had: the brief is still written."""
    try:
        from edgewise.brief import predict, story

        return story.story(ctx, i, predict.download())
    except Exception:  # noqa: BLE001 - Yahoo down or a thin history must not stop the brief
        return None


# ── the brief ─────────────────────────────────────────────────────────────────────────────────────
def build(ctx: Context, date: Any = None, live: bool = False) -> dict[str, Any]:
    i = ctx.row(date if date is not None else ctx.last_date())
    if not np.isfinite(ctx.index["close"].iloc[i]):
        raise DataError(f"Yahoo has no composite close for {ctx.dates[i].date()} yet.")
    r = day_frame(ctx, i)
    sc = scorecard()
    # imported late: picks reads the strategy grades, which import the backtest engine
    from edgewise.brief import outlook
    from edgewise.brief import picks as pickmod

    pk = pickmod.build(ctx, i, r)  # only setups fired by a strategy graded picks.min_grade or better; often none
    bars: dict[tuple[str, str], pd.DataFrame] = {}
    screener = live and i == ctx.row(ctx.last_date())  # a past day is replayed: the scan only reads the newest session
    if screener:
        sc_picks = pickmod.screened(ctx, i, r, pk["strategies"])
        bars = sc_picks.pop("bars")
        pk = {**pk, **sc_picks}
    picks: dict[str, list[dict[str, Any]]] = {k: pk[k] for k in pickmod.PICK_KINDS}
    tiers: dict[str, list[str]] = {}
    for tier in ("priority", "speculative", "wait", "defensive"):
        part = r[r["tier"] == tier].sort_values("flow", ascending=tier == "defensive")
        tiers[tier] = list(part.index[:12])
    watch = [str(w).rpartition(":")[2] for w in (_markets().get("watchlists") or {}).get("idx") or []]
    order = [p["ticker"] for k in pickmod.PICK_KINDS for p in picks[k]]
    order += [w for w in watch if w in ctx.p["close"].columns and np.isfinite(ctx.p["close"][w].iloc[i])]
    order += list(r.sort_values("value20", ascending=False).index)
    seen: list[str] = []
    for t in order:
        if t not in seen:
            seen.append(t)
    n_picked = len({p["ticker"] for k in pickmod.PICK_KINDS for p in picks[k]})  # every pick gets its page and chart
    cards = [card(ctx, i, t, r) for t in seen[: max(int(ctx.cfg["cards"]), n_picked)]]
    for kind in pickmod.PICK_KINDS:  # the position box goes on the pick's own chart
        from edgewise.brief import drawings
        for p in picks[kind]:
            c = next((c for c in cards if c["ticker"] == p["ticker"]), None)
            row = p.pop("scan", None)
            if row and row["tf"] not in pickmod.SWING_TFS:  # read on hourly bars: its own hourly chart
                p["chart"] = _hourly_chart(bars[(p["ticker"], row["tf"])], p["plan"], kind, ctx.idx_cfg["tick_size_bands"])
            elif c:
                c["drawings"].append(drawings.position(c["candles"][-1]["t"], p["plan"], c["tick"], kind))
            if row and c:
                from edgewise.brief import analysis
                from edgewise.strategies.spec import load_spec
                p["analysis"] = analysis.analyse(row, load_spec(ROOT / row["spec"]), bars[(p["ticker"], row["tf"])], p,
                                                 p.get("chart") or c, c)
    if screener:  # each picked stock's fundamental read (D-159): today's statements, so never on a replayed day
        from edgewise.research import fundamental
        from edgewise.research import stock as stockmod

        fx = ctx.outside.get("USDIDR=X")
        usd = stockmod._f(fx["close"].iloc[i]) if fx is not None else None
        reads: dict[str, dict[str, Any]] = {}
        for p in (p for k in pickmod.PICK_KINDS for p in picks[k]):
            if p["ticker"] not in reads:
                try:
                    snap = stockmod.snapshot(ctx, p["ticker"], i)
                    reads[p["ticker"]] = (fundamental.read(p["ticker"], snap["close"], snap["market_cap"], usd)
                                          or {"error": "Yahoo's statements have no pre-tax profit line to judge."})
                except Exception as e:  # noqa: BLE001 - one stock without statements must not stop the brief
                    reads[p["ticker"]] = {"error": str(e)[:160]}
            p["fundamentals"] = reads[p["ticker"]]
    night = ctx.night.iloc[i]
    shown = [p for k in pickmod.PICK_KINDS for p in picks[k]]
    passed = bool(shown) and all(p.get("fired", True) and (p["strategy"]["grade"] or "F") in "AB" for p in shown)  # every gate passed for each source
    out = {
        "date": ctx.dates[i].date().isoformat(), "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "decision_time": f"{ctx.cfg['decision_time']} Asia/Jakarta",
        "status": {"validated": passed, "paper_only": True,
                   "note": pk["note"] + (" Every pick's strategy passed all backtest gates; a forward test is still "
                                         "the proof. Paper only." if passed else " Paper only.")},
        "pick_rules": {"source": "screener" if screener else "strategies", "min_grade": pk["min_grade"], "note": pk["note"], "strategies": pk["strategies"],
                       "max": {k: int(ctx.cfg["picks"][k]["show_max"]) for k in pickmod.PICK_KINDS}},
        "outlook": outlook.outlook_view(ctx, i),  # the measured daily view: what is predictable and what is not
        "story": _story(ctx, i) if live else None,  # the day in words, levels and scenarios (needs the long driver history)
        "index": index_view(ctx, i), "morning_check": morning_table(ctx, i),
        "outside": outside_view(ctx, i), "vix": vix_view(ctx, i), "breadth": breadth(ctx, i, r), "foreign": foreign_view(ctx, i, r),
        "picks": picks, "risk_map": tiers, "stocks": cards, "scorecard": sc,
        "live": live_record(ctx) if live else None,
        "headlines": headlines(ctx.cfg) if live else [],
        "notes": [
            ("Foreign flow is the exchange's own daily summary, in shares; rupiah figures are shares x close, a proxy "
             "within about 10% of the totals news sites quote. " if "fbuy" in ctx.p else
             "Foreign flow is not loaded (run `python -m edgewise brief --update`). ")
            + "Broker summaries (which broker bought and sold) need paid data, so a money-flow label from daily bars "
              "stands in for the deck's broker reading.",
            ("Outside markets show the last close that was final at 16:30 Jakarta. The same day's US session comes "
             "later: use the morning table before the open."),
            ("Past sessions use the stocks listed on that day, delisted ones included." if "fbuy" in ctx.p else
             "The stock list is what Yahoo lists today, so past briefs never saw stocks that were later delisted."),
        ],
        "night_known": ({"spx_pct": 100 * float(night["spx"]), "bar_date": pd.Timestamp(night["date"]).date().isoformat()}
                        if bool(night["fresh"]) and i + 1 < len(ctx.dates) else None),
    }
    return sanitize(out)


def path_for(date: str) -> Path:
    return BRIEFS / f"{date}.json"


def write(date: Any = None, ctx: Context | None = None, live: bool = True) -> Path:
    ctx = ctx or Context.load()
    b = build(ctx, date, live=live)
    p = path_for(b["date"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    if live:  # the vault keeps the newest brief as a note; replays of old days do not rewrite history there
        from edgewise.brief import report
        report.brief_note(b)
    return p


def saved(date: str | None = None) -> dict[str, Any] | None:
    if date is None:
        files = sorted(x for x in BRIEFS.glob("20*.json"))
        if not files:
            return None
        return json.loads(files[-1].read_text(encoding="utf-8"))
    p = path_for(date)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
