"""Two IDX books on paper that buy into a stock's trend and leave late (round 19, rescue_stocks lab, as rebuilt by its reviewer).

- IDX Trend State Book: candidates are liquid stocks over their 50-day average, 50-day over 200-day, up more than 25% in 252
  sessions, on days when over half of the liquid stocks are above their own 50-day average.
- IDX Rescue Book: candidates are liquid stocks on which one of eleven older YAML rules fires that day.

Both rank the day's candidates and buy the best at the next open. A year is traded by five versions of ranking, slots, sizing,
index gate and exit, a fifth of the money each (`config/round19/idx_trend_state.json`). They share one ledger: a holding is
keyed `BBCA.JK#2`, version 2's own BBCA, so each version keeps its own slots, exits and money, and two may hold one stock.
The calculation is `scripts/research/round19/review_rescue_stocks/book.py` and `sim.c`, on the last session only.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data.snapshot import idx_tick
from edgewise.forwardtest import bot, idx_panel
from edgewise.forwardtest import stock_book as sb

EXITS = {0: (60, 3.0), 1: (126, 4.0), 2: (250, 5.0), 3: (250, 0.0)}  # longest hold in sessions, ATRs under the 22-day high
FLOOR, PRICE, UP, BREADTH = 1e9, 60, 0.25, 0.5
STOP_ATR = 3.0
RULES = ["idx-calm-uptrend-v3", "idx-calm-uptrend-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v10",
         "idx-elliott-wave3-swing-v11", "idx-harmonic-prz-swing-v2", "idx-turtle-breakout-sweep",
         "idx-turtle-breakout-sweep-v2", "idx-near-high-squeeze-release-momentum", "idx-daily-prior-day-high-break",
         "idx-daily-gap-down-reversal"]


def picks(book: str, year: int) -> list[str]:
    """The five versions for a year, else the latest made before it, else the first ever made."""
    made = json.loads((bot.ROOT / "config/round19/idx_trend_state.json").read_text(encoding="utf-8"))[book]
    return made[max((y for y in made if int(y) <= year), default=min(made))]


# ── the facts of one session ──
def adjusted(P: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """The panel with dividends taken out of the old prices (the last row stays as quoted) and quiet days filled flat."""
    names = sorted(P["close"].columns)
    raw = {k: P[k].reindex(columns=names).to_numpy(float) for k in ("open", "high", "low", "close", "volume", "div")}
    close = pd.DataFrame(raw["close"]).where(lambda x: x > 0)
    cut = (raw["div"] / close.ffill().shift(1).to_numpy())
    cut = 1 - np.where((cut > 0) & (cut < 0.5), cut, 0.0)
    adj = np.vstack([np.cumprod(cut[::-1], axis=0)[::-1][1:], np.ones((1, len(names)))])
    traded = np.all([raw[k] > 0 for k in ("open", "high", "low", "close", "volume")], axis=0)
    C = (close * adj).ffill().to_numpy()
    O, H, L = (np.where(traded, raw[k] * adj, C) for k in ("open", "high", "low"))
    return {"names": names, "days": P["close"].index, "O": O, "H": np.maximum(H, np.maximum(O, C)),
            "L": np.minimum(L, np.minimum(O, C)), "C": C, "quoted": close.ffill().to_numpy()[-1], "traded": traded,
            "value": np.where(traded, raw["volume"] * raw["close"], 0.0), "listed": close.notna().to_numpy()[-1],
            "index": P["index"]["close"].to_numpy(float)}


def facts(A: dict[str, Any], state: bool = True) -> dict[str, Any]:
    """Every number the rule reads at the last session. `state` False = liquidity only, the Rescue Book's own rules choose."""
    C, tr = A["C"], A["traded"]
    if len(C) < 253 or not np.isfinite(A["index"][-251:]).all():
        raise RuntimeError("the rule needs 253 sessions of stock and index prices")
    c = C[-1]
    pc = C[-23:-1]
    ranges = np.fmax(A["H"][-22:] - A["L"][-22:], np.fmax(abs(A["H"][-22:] - pc), abs(A["L"][-22:] - pc)))
    atr = ranges[-14:].mean(0)
    s50, s100, s200 = (C[-n:].mean(0) for n in (50, 100, 200))
    liquid = (A["value"][-20:].mean(0) >= FLOOR) & (A["quoted"] >= PRICE) & (tr[-20:].mean(0) >= 0.9 - 1e-6) & A["listed"]
    seen = liquid & np.isfinite(s50)
    breadth = float((seen & (c > s50)).sum() / max(seen.sum(), 1))
    ok = liquid & tr[-1]
    if state:
        ok = ok & (c > s50) & (s50 > s200) & (c / C[-253] - 1 > UP) & (breadth > BREADTH)
    # momentum left after the market's part, 250 to 10 sessions back, over the noise of the last 120
    r = C[-250:] / C[-251:-1] - 1
    m = A["index"][-250:] / A["index"][-251:-1] - 1
    beta = ((r * m[:, None]).mean(0) - r.mean(0) * m.mean()) / m.var()
    r1, m1 = r[-120:], m[-120:]
    noise = r1.var(0) - 2 * beta * ((r1 * m1[:, None]).mean(0) - r1.mean(0) * m1.mean()) + beta**2 * m1.var()
    mom = (r[:-10].sum(0) - beta * m[:-10].sum()) / np.sqrt(np.maximum(noise, 1e-9))
    calm = -atr / c
    ok = ok & np.isfinite(mom) & np.isfinite(calm)
    F = {"ok": ok, "mom": mom, "calm": calm, "breadth": breadth, "c": c, "atr": atr, "atr22": ranges.mean(0),
         "hh": A["H"][-22:].max(0), "s100": s100, "s200": s200, "traded": tr[-1], "quoted": A["quoted"],
         "bull": bool(A["index"][-1] > A["index"][-200:].mean()), "names": A["names"], "days": A["days"]}
    return rank(F)


def rank(F: dict[str, Any]) -> dict[str, Any]:
    """Scores among the session's candidates only; NaN for the rest."""
    F["mom"], F["calm"] = (np.where(F["ok"], F[k], np.nan) for k in ("mom", "calm"))
    share = lambda x: pd.Series(x).rank(pct=True).to_numpy(np.float32)  # float32 so equal sums tie as they did in the test
    F["sum"] = share(F["mom"]) + share(F["calm"])
    return F


# ── the orders ──
def money(L: dict[str, Any], slot: int, equity0: float) -> float:
    """What version `slot` is worth: its fifth of the start, its closed trades and its open ones, as in its own account."""
    mine = lambda s: s.endswith(f"#{slot}")
    return (equity0 / 5 + sum(t["pnl"] for t in L["trades"] if mine(t["sym"]))
            + sum(p["qty"] * p["price"] + p["got"] - p["paid"] for s, p in L["positions"].items() if mine(s)))


def leaves(F: dict[str, Any], j: int, held: int, exit_: int) -> bool:
    cap, atrs = EXITS[exit_]
    c = F["c"][j]
    return bool(held >= cap or (exit_ != 3 and c < F["hh"][j] - atrs * F["atr22"][j])
                or (exit_ in (1, 3) and c < F["s100"][j]) or (exit_ == 2 and c < F["s200"][j]))


def orders(F: dict[str, Any], L: dict[str, Any], book: str, equity0: float) -> list[dict[str, Any]]:
    """Exits on the close, then the best candidates into each version's free slots, all at the next open."""
    session, out = F["days"][-1], []
    bands, buy, sell = sb._idx_cfg()["tick_size_bands"], 1 + sb.VENUE["idx"]["buy"], 1 - sb.VENUE["idx"]["sell"]
    at = {s: j for j, s in enumerate(F["names"])}
    waiting = {o["sym"] for o in L["orders"]}
    for slot, version in enumerate(picks(book, session.year), 1):
        ranking, slots, sized, gated, exit_ = version.split("|")
        mine = {s: p for s, p in L["positions"].items() if s.endswith(f"#{slot}")}
        worth = money(L, slot, equity0)
        cash = worth - sum(p["qty"] * p["price"] for p in mine.values())
        for s, p in list(mine.items()):
            j = at.get(s.split("#")[0])
            old = picks(book, int(p["day"][:4]))[slot - 1] != version
            if s in waiting or j is None or not F["traded"][j]:
                continue  # a sale that could not fill keeps its slot, as in the test
            if old or leaves(F, j, int((F["days"] >= p["day"]).sum()), int(exit_)):
                out.append({"sym": s, "sell": 1.0, "at": "open", "why": "version replaced" if old else "trend over"})
                cash += p["qty"] * p["price"] * sell
                del mine[s]
        if gated == "1" and not F["bull"]:
            continue
        score = F[ranking]
        for j in np.argsort(-score, kind="stable"):  # NaN sorts last
            if len(mine) >= int(slots) or not np.isfinite(score[j]):
                break
            s, px = f"{F['names'][j]}#{slot}", float(F["quoted"][j])
            if s in mine:
                continue
            want = worth / int(slots) * (min(1.5, 0.03 / (F["atr"][j] / F["c"][j])) if sized == "1" else 1.0)
            want = min(want, cash / buy)
            lot = 100 * (px + idx_tick(px, bands))
            if want < lot:
                continue  # one lot costs more than the slot: the next name gets it
            out.append({"sym": s, "buy": float(want * buy / L["equity"]), "at": "open", "stop_dist": STOP_ATR * float(F["atr"][j]),
                        "why": f"version {slot}, {int(np.isfinite(score).sum())} candidates"})
            cash -= math.floor(want / lot) * lot * buy
            mine[s] = {}
    return out


# ── the Rescue Book's candidates ──
@lru_cache(maxsize=1)
def _specs() -> list[Any]:
    from edgewise.strategies.spec import load_spec

    return [load_spec(bot.ROOT / f"strategies/{r}.yaml") for r in RULES]


def fires(A: dict[str, Any], names: np.ndarray) -> np.ndarray:
    """Which of these stocks get a long entry from any of the eleven rules at the last session."""
    from edgewise.backtest.engine import build_signals

    out = np.zeros(len(A["names"]), bool)
    for j in np.flatnonzero(names):
        k = A["traded"][:, j]
        c = A["C"][k, j]
        df = pd.DataFrame({"open": A["O"][k, j], "high": A["H"][k, j], "low": A["L"][k, j], "close": c,
                           "volume": A["value"][k, j] / c},
                          index=pd.DatetimeIndex(A["days"][k]).tz_localize("Asia/Jakarta").tz_convert("UTC"))
        df.attrs["symbol"] = "IDX:" + A["names"][j].removesuffix(".JK")
        out[j] = len(df) >= 60 and any(bool(build_signals(spec, df)["long_entry"].iloc[-1]) for spec in _specs())
    return out


def _context(session: pd.Timestamp) -> None:
    """The rules read a missing market label or breadth row as "no": refuse to run on one."""
    from edgewise.data import breadth, regime

    if session not in regime.table("idx").index:
        raise RuntimeError(f"no IHSG close for {session.date()} in the rules' own feed yet")
    for _ in range(2):
        table = breadth.table("idx")
        if table is not None and session in table.index:
            return
        breadth.build("idx")
    raise RuntimeError(f"the breadth table has no {session.date()} row yet")


# ── the two books ──
def decide_trend(session: pd.Timestamp, L: dict[str, Any]) -> list[dict[str, Any]]:
    return orders(facts(adjusted(idx_panel.load(session))), L, "trend", TREND.equity0)


def decide_rescue(session: pd.Timestamp, L: dict[str, Any]) -> list[dict[str, Any]]:
    A = adjusted(idx_panel.load(session))
    F = facts(A, state=False)
    _context(session)
    F["ok"] = F["ok"] & fires(A, F["ok"])
    return orders(rank(F), L, "rescue", RESCUE.equity0)


def bars(syms: list[str], since: pd.Timestamp) -> sb.Bars:
    """Yahoo's bars under the tagged names."""
    got = sb.yahoo(sorted({s.split("#")[0] for s in syms}), since)
    return {s: got[s.split("#")[0]] for s in syms if s.split("#")[0] in got}


TREND = sb.Book(rule="idx-trend-state", file="idx_trend_state.json", venue="idx", decide=decide_trend, halt_pct=29, tier="WIN",
                tested={"year_pct": 19.4, "sharpe": 1.21, "max_drawdown_pct": 23, "window": "2008 to 2026-12"},
                equity0=1e8, bars=bars)
RESCUE = sb.Book(rule="idx-rescue-pool", file="idx_rescue.json", venue="idx", decide=decide_rescue, halt_pct=39, tier="MOONSHOT",
                 tested={"year_pct": 22.3, "sharpe": 1.27, "max_drawdown_pct": 31, "window": "2008 to 2026-12"},
                 equity0=1e8, bars=bars)


def tick(now: float | None = None) -> None:
    sb.tick(TREND, now)
    sb.tick(RESCUE, now)


def status(book: sb.Book = TREND) -> dict[str, Any]:
    """The account, with plain tickers and the version beside each, and what every version is worth."""
    out = sb.status(book)
    L = sb.BLANK | bot._read(book.file, {}, "idx")
    split = lambda d, k: d | {k: d[k].split("#")[0], "version": int(d[k].split("#")[1])}
    out |= {"positions": [split(p, "symbol") for p in out["positions"]], "orders": [split(o, "sym") for o in out["orders"]],
            "trades": [split(t, "sym") for t in out["trades"]]}
    year = pd.Timestamp.now(tz="Asia/Jakarta").year
    out["versions"] = [{"version": i, "rule": v, "equity": round(money(L, i, book.equity0), 2),
                        "names": sum(s.endswith(f"#{i}") for s in L["positions"])}
                       for i, v in enumerate(picks("trend" if book is TREND else "rescue", year), 1)]
    return out
