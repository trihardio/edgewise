"""Two Jakarta stock books on one neural ranking (round 19, lab ml_idx): "Neural Rank Book" (WIN) and "Neural Three" (MOONSHOT).

Every 5th session, after the close, every liquid stock gets a score: 0.75 x the mean day-percentile of six groups of four small
nets (trained once on data to 2026, never refitted here) + 0.25 x the day-percentile of 252-session return over 250-session
volatility. Sell what left the best 4 x N, buy the best N until N are held, 1/N of the account each, at the next open. The
ten-name book buys only while over 40% of stocks are above their 50-day average; a shut gate never forces a sale. No stop, no target.

The nets eat 51 day-ranks of price and volume facts and ten market facts (`facts`, the lab's build.py on one session). The share
price itself is not one of them: split-adjusted history would give away later splits. Dividends count in every return, after tax.
"""

from __future__ import annotations

import json
import time
from functools import lru_cache, partial
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgewise.brief import data
from edgewise.forwardtest import idx_panel
from edgewise.forwardtest import stock_book as sb

CONFIG = Path(__file__).resolve().parents[3] / "config" / "round19"
FIXED = json.loads((CONFIG / "idx_neural.json").read_text(encoding="utf-8"))  # exchange sector codes, and the calendar's anchor
# shortcut: the anchor must be inside the panel's 800 sessions (to early 2030); move it by a multiple of 5 with the January nets
ANCHOR, EVERY = pd.Timestamp(FIXED["anchor"]), 5
GROUPS = ("x20", "x60", "x120", "tr", "trm", "x60m")
KEEP, GATE, ADV, MIN_VALUE, MIN_PRICE = 4, 0.40, 0.05, 1e9, 60
Panel = dict[str, pd.DataFrame]


@lru_cache(maxsize=1)
def nets() -> dict[str, np.ndarray]:
    with np.load(CONFIG / "idx_neural_nets_2027.npz") as z:
        return {k: z[k] for k in z.files}


def exchange(p: Panel) -> Panel:
    """The exchange's own daily summary for the panel's sessions, the lab's source. Yahoo leaves some rights issues
    unadjusted (PACK fell 92% there in a day it did not fall), which wrecks a year of facts; `prev` here is always adjusted."""
    days, cols = p["index"].index, ["prev", "high", "low", "close", "volume"]
    path = data.CACHE / "idx_official.parquet"
    x = pd.read_parquet(path, columns=["date", "code", *cols], filters=[("date", ">=", days[0]), ("date", "<=", days[-1])])
    x["date"] = pd.DatetimeIndex(x["date"]).as_unit("ns")
    late = days.difference(x["date"].unique())
    if len(late) > 10:
        raise RuntimeError(f"the exchange file misses {len(late)} sessions: run the daily brief's update")
    for d in late:  # the brief has not stored them yet; it owns the file, so they stay in memory
        rows = [{"date": d, "code": r["StockCode"], "prev": r["Previous"], "high": r["High"], "low": r["Low"],
                 "close": r["Close"], "volume": r["Volume"]} for r in data._official("GetStockSummary", d)]
        x = pd.concat([x, pd.DataFrame(rows, columns=x.columns)], ignore_index=True)
        time.sleep(1)
    x = x.drop_duplicates(["date", "code"], keep="last")
    out = {k: x.pivot(index="date", columns="code", values=k).astype(float).add_suffix(".JK") for k in cols}
    if not out["close"].index.equals(days):
        raise RuntimeError(f"the exchange and Yahoo disagree on the sessions, or {days[-1].date()} is not out yet")
    seen = p["volume"].iloc[-1]
    seen = seen.index[seen > 0]
    cover = out["volume"].iloc[-1].reindex(seen).gt(0).mean()
    if not cover >= idx_panel.MIN_COVER:
        raise RuntimeError(f"the exchange's {days[-1].date()} summary has only {cover:.0%} of the traded names")
    return out


def total_return(p: Panel, w: Panel) -> dict[str, Any]:
    """The lab's frames: C, H, L with dividends reinvested after 10% tax, R the real price, X the IHSG."""
    traded = (w["volume"] > 0) & (w["high"] > 0) & (w["low"] > 0) & (w["close"] > 0)
    close, prev = w["close"].where(w["close"] > 0), w["prev"].where(w["prev"] > 0)
    real = close.ffill()
    action = prev / real.shift(1)  # a split or rights issue: the reference price is not the last close
    action = action.where((action - 1).abs() > 1e-4, 1.0).fillna(1.0)
    same = lambda d: d.reindex(index=real.index, columns=real.columns).fillna(0)
    yielded = same(p["div"] / p["close"].ffill()).clip(upper=0.3) * 0.9
    level = (1 + (real / (real.shift(1) * action) - 1).fillna(0) + yielded).cumprod()
    scale = level / real
    return {"C": level.where(traded), "H": (w["high"] * scale).where(traded), "L": (w["low"] * scale).where(traded),
            "R": w["close"].where(traded), "V": w["volume"].where(traded), "D": same(p["div"]), "X": p["index"]["close"]}


def facts(m: dict[str, Any], sectors: dict[str, str]) -> pd.DataFrame:
    """The last session's facts, one row a tradable stock, plus `value20` (rupiah a day) for the size limit."""
    traded, last, high_, low_ = m["C"].notna(), m["C"].ffill(limit=60), m["H"], m["L"]
    ret, value, index = last / last.shift(1) - 1, (m["R"] * m["V"]).fillna(0), m["X"]
    ixret = index.pct_change()
    v20 = value.rolling(20, min_periods=20).mean()
    ok = traded & (traded.rolling(20, min_periods=20).mean() >= 0.9) & (traded.cumsum() >= 60)
    ok = (ok & (m["R"] >= MIN_PRICE) & (v20 >= MIN_VALUE)).iloc[-1]
    names, out = ok.index[ok], {}

    def put(name: str, frame: pd.DataFrame | pd.Series, rank: bool = True) -> None:
        row = frame.iloc[-1] if isinstance(frame, pd.DataFrame) else frame
        row = row[names].replace([np.inf, -np.inf], np.nan)
        out[name] = row.rank(pct=True) if rank else row

    lg = np.log(last)
    for n in (1, 5, 10, 21, 63, 126, 252, 500):
        put(f"mom{n}", lg - lg.shift(n))
    put("mom12_1", lg.shift(21) - lg.shift(252))
    put("mom6_1", lg.shift(21) - lg.shift(126))
    put("mom12_7", lg.shift(126) - lg.shift(252))
    for n in (20, 60, 250, 750):
        put(f"hi{n}", last / last.rolling(n, min_periods=int(0.8 * min(n, 250))).max())
    put("lo60", last / last.rolling(60, min_periods=48).min())
    put("lo250", last / last.rolling(250, min_periods=200).min())
    for n in (20, 50, 100, 200):
        put(f"ma{n}", last / last.rolling(n, min_periods=int(0.9 * n)).mean())
    vol = {n: ret.rolling(n, min_periods=int(0.75 * n)).std() for n in (20, 60, 250)}
    for n, v in vol.items():
        put(f"vol{n}", v)
    year = last / last.shift(252) - 1
    put("volr", vol[20] / vol[250])
    put("smooth", year / vol[250])
    put("smooth6", (last / last.shift(126) - 1) / vol[60])
    up, down = (ret > 0).astype(float), (ret < 0).astype(float)
    put("fip", (up - down).rolling(250, min_periods=200).mean())
    put("fip60", (up - down).rolling(60, min_periods=50).mean())
    put("flat60", ((ret == 0) & traded).astype(float).rolling(60, min_periods=50).mean())
    put("max21", ret.rolling(21, min_periods=15).max())
    put("min21", ret.rolling(21, min_periods=15).min())
    put("skew60", ret.iloc[-60:].rolling(60, min_periods=50).skew())
    year_mean = lambda d: d.rolling(250, min_periods=200).mean()
    cov = year_mean(ret.mul(ixret, axis=0)) - year_mean(ret).mul(year_mean(ixret), axis=0)
    beta = cov.div(ixret.rolling(250, min_periods=200).var(), axis=0)
    put("beta", beta)
    put("resmom", (ret - beta.mul(ixret, axis=0)).rolling(231, min_periods=180).sum().shift(21) / vol[250].shift(21))
    put("val20", v20)
    put("valtr", v20 / value.rolling(250, min_periods=200).mean())
    put("volshock", value.rolling(5).mean() / value.shift(5).rolling(60, min_periods=50).mean())
    put("vshock1", value / v20.shift(1))
    put("upval", (value * up).rolling(20).sum() / value.rolling(20).sum())
    put("upval60", (value * up).rolling(60).sum() / value.rolling(60).sum())
    put("illiq", (ret.abs() / (value / 1e9).where(value > 0)).rolling(20, min_periods=15).mean())
    in_range = ((m["C"] - low_) / (high_ - low_).where(high_ > low_)).fillna(0.5)
    put("cloc", in_range)
    put("cloc20", in_range.rolling(20, min_periods=15).mean())
    width = (high_ - low_) / m["C"]
    put("range", width.rolling(10, min_periods=8).mean() / width.rolling(100, min_periods=80).mean())
    put("dy", m["D"].rolling(250, min_periods=200).sum() / m["R"])

    ma50 = last.rolling(50, min_periods=45).mean()
    quarter, year, above = (last / last.shift(63) - 1).iloc[-1][names], year.iloc[-1][names], (last > ma50).iloc[-1][names]
    sector = pd.Series([sectors.get(s.removesuffix(".JK"), "?") for s in names], names)
    sec63, sec252 = quarter.groupby(sector).transform("median"), year.groupby(sector).transform("median")
    put("sec63", sec63)
    put("sec252", sec252)
    put("secbr", above.astype(float).groupby(sector).transform("mean"), rank=False)
    put("rel63", quarter - sec63)
    put("rel252", year - sec252)

    known = (traded & ma50.notna()).iloc[-1]
    near = (last >= 0.95 * last.rolling(250, min_periods=200).max()).iloc[-1]
    total = value.sum(axis=1)
    market = {"br": (last > ma50).iloc[-1][known].mean(), "nhi": near[names].mean(), "umed63": quarter.median(),
              "udisp": quarter.std(), "x200": (index / index.rolling(200).mean() - 1).iloc[-1],
              "x50": (index / index.rolling(50).mean() - 1).iloc[-1], "xvol": ixret.rolling(60).std().iloc[-1] * 243**0.5,
              "x63": (index / index.shift(63) - 1).iloc[-1], "xdd": (index / index.rolling(250).max() - 1).iloc[-1],
              "uval": np.log(total.rolling(20).mean() / total.rolling(250).mean()).iloc[-1]}
    return pd.DataFrame(out).assign(**{f"m_{k}": v for k, v in market.items()}, value20=v20.iloc[-1][names])


def score(day: pd.DataFrame) -> pd.Series:
    """Best first. A stock without a 252-session return gets no score (the lab's rule), so a listing waits about a year."""
    z, votes = nets(), []
    for g in GROUPS:
        x = (day[list(z[f"{g}_cols"])].to_numpy(float) - z[f"{g}_mu"]) / z[f"{g}_sd"]
        x, out = np.clip(np.nan_to_num(x, nan=0.0), -4, 4), 0.0
        for k in range(4):
            h = np.maximum(x @ z[f"{g}_{k}_w0"] + z[f"{g}_{k}_b0"], 0)
            h = np.maximum(h @ z[f"{g}_{k}_w1"] + z[f"{g}_{k}_b1"], 0)
            out = out + (h @ z[f"{g}_{k}_w2"] + z[f"{g}_{k}_b2"])[:, 0] / 4
        votes.append(pd.Series(out, day.index).rank(pct=True))
    s = 0.75 * sum(votes) / len(votes) + 0.25 * day["smooth"].rank(pct=True)
    return s.dropna().sort_values(ascending=False, kind="stable")


def due(days: pd.DatetimeIndex) -> bool:
    """Is the last session one of the lab's every-5th? Counted from the anchor, so a day the Mac slept shifts nothing."""
    if ANCHOR not in days:
        raise RuntimeError(f"the calendar anchor {ANCHOR.date()} is not in the panel")
    return (len(days) - 1 - days.get_loc(ANCHOR)) % EVERY == 0


@lru_cache(maxsize=1)
def ranking(session: pd.Timestamp) -> tuple[pd.Series, pd.Series, float] | None:
    """Scores best first, rupiah traded a day and market breadth; None between rebalances. Both books share one calculation."""
    p = idx_panel.load(session)
    if not due(p["index"].index):
        return None
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    day = facts(total_return(p, exchange(p)), FIXED["sectors"])
    return score(day), day["value20"], float(day["m_br"].iloc[0])


def orders(ranked: pd.Series, value20: pd.Series, breadth: float, held: list[str], n: int, gated: bool) -> list[dict[str, Any]]:
    if len(ranked) < 2 * n:
        return []
    best = list(ranked.index)
    sells = [s for s in held if s not in best[:KEEP * n]]
    room = n - len(held) + len(sells)
    buys = [s for s in best[:n] if s not in held][:room] if not gated or breadth > GATE else []
    return ([{"sym": s, "at": "open", "sell": 1.0, "why": f"fell out of the best {KEEP * n}"} for s in sells]
            + [{"sym": s, "at": "open", "buy": 1 / n, "max_value": ADV * float(value20[s]), "why": f"ranked {best.index(s) + 1}"}
               for s in buys])


def decide(n: int, gated: bool, session: pd.Timestamp, ledger: dict[str, Any]) -> list[dict[str, Any]]:
    r = ranking(pd.Timestamp(session))
    return [] if r is None else orders(*r, list(ledger["positions"]), n, gated)


WINDOW = "2011-01 to 2026-12-21, reviewer's rebuild"
# Stop rules: the worst fall of any single net set in the review (37.6% and 51.0%). Its headline falls are for an average of
# five sets, and one set is what trades here. Set on 2026-12-22, before the first trade.
RANK = sb.Book(rule="idx-neural-rank", file="idx_neural_rank.json", venue="idx", decide=partial(decide, 10, True), halt_pct=38,
               tier="WIN", tested={"year_pct": 33.0, "sharpe": 1.50, "max_drawdown_pct": 24.3, "window": WINDOW}, equity0=1e8)
THREE = sb.Book(rule="idx-neural-three", file="idx_neural_three.json", venue="idx", decide=partial(decide, 3, False), halt_pct=51,
                tier="MOONSHOT", tested={"year_pct": 48.6, "sharpe": 1.57, "max_drawdown_pct": 39.1, "window": WINDOW}, equity0=1e8)
BOOKS = (RANK, THREE)


def tick(now: float | None = None) -> None:
    for b in BOOKS:
        sb.tick(b, now)


def status() -> list[dict[str, Any]]:
    return [sb.status(b) for b in BOOKS]
