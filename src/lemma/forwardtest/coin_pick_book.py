"""Coin Pick Book on paper: every day the ten best coins long and the ten worst short, by facts picked blind each January (round 22, lab picks_coins).

The rule is `scripts/research/round22/picks_coins/` (b4_facts.py, b10_clean.py, b5_blind.py, b6_family.py, f1_book.py), copied and not changed
(tests/test_coin_pick_book.py gives the lab's facts and score again):
- Coins: the 200 Binance USDT perps that traded most in the calendar month before, 30+ days old, at least $2M a day. 36 facts of each at the close of
  the UTC day: who is buying, funding, open interest, the crowd, returns, swings and size. Open interest and the crowd count only for last month's top 100.
- Eight ways of choosing facts and signs, made each January from earlier years only (`config/round22/coin_pick_book.json`; no year in there, no
  trade), each with today's rank alone and with its 14-day mean: 16 books, averaged.
- At 04:00 UTC a new seventh of the account goes into the picks, half a side, less in coins that move more. A trade leaves at its stop (where 1
  coin-week in 50 reached), at its target (1 in 20), or after 7 days. The stop counts first when one hour holds both.
- No long in a coin that costs over 100% a year to borrow on one of the last 3 days, or that unlocks over 5% of its supply within 30 days.
- THE ACCOUNT TRADES THE DIFFERENCE IN UNITS. A coin that leaves with one slice and enters with the next is not closed and bought again: the review
  measured 13 points a year for this. Here the 16 books share one account, so their opposite trades cancel too.
- A short's stop is never more than 60% away, as the reviewer advised: one short in his rebuild cost 2.5 times its position.
- Costs: 0.05% a side plus 0.02% (BTC, ETH, BNB, SOL, XRP), 1% (memecoins) or 0.10% (the rest); real funding.

The picks are made from 03:30 UTC and traded at 04:02:30, when the 04:00 funding is posted. Stops and targets are resting orders: each closed hour is
checked, and a level that was touched fills at that level, or at the hour's open when it opened past it. Facts come from the files Flow Book v2, the ML
Book and Big Money Lean keep; what is missing in them is read here. Own 100,000 USDT account in `coin_pick_book.json`; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import big_money_lean as bm
from lemma.forwardtest import bot
from lemma.forwardtest import coin_ban as cb
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import flow_v2 as f2
from lemma.forwardtest import ml_crypto as ml
from lemma.screener import coin_rank
from lemma.screener.crypto import Binance, _get

log = logging.getLogger(__name__)
RULE, FILE = "crypto-coin-pick-book", "coin_pick_book.json"
CONFIG = bot.ROOT / "config/round22"
PICKS: dict[str, list[dict[str, Any]]] = json.loads((CONFIG / "coin_pick_book.json").read_text(encoding="utf-8"))["picks"]
CACHE = bot.ROOT / "data" / "cache" / "coin_pick_book"
TESTED = {"sharpe": 1.5, "year_pct": 35.4, "max_drawdown_pct": 22.4, "window": "2022-01 to 2026-12-20",
          "note": "The lab's figures, which the reviewer says to keep; his own rebuild made 39.5% a year, Sharpe 1.63, worst fall 18.1%. "
                  "Plan on 20% a year."}
HALT = 28.0          # percent under the peak: 1.25 x 22.4, the lab's fall, because the lab's facts are the ones traded here; frozen 2026-12-25
TOP, MEMBERS, SIDE, SLICES, MEAN = 200, 100, 10, 7, 14   # coins ranked; with open-interest facts; picks a side; days a trade lasts; days of the mean rank
MIN_COINS = 30       # ranked coins a day needs
BAN = {"borrow": 1.0, "jump": .05, "days": 30}
MEME = .0105         # a side, in memecoins
HOUR, DAY = 3_600, 86_400
READY, FILL = 3.5 * HOUR, 4 * HOUR   # seconds after 00:00 UTC
LAG = 150            # seconds an hour's funding stamp gets to be posted
SECONDS = 60.0       # most time one try may spend on missing history
RETRY = 300
FILED = ("buy_oi7", "buy_oi28", "oi_chg7", "oi_chg30", "oi_size", "crowd7", "crowd_chg", "top7")  # facts from the positioning files
BLANK = fb.BLANK | {"trades": [], "plan": None, "hour": None, "filled": None}


# ── the rule ──
def facts(D: dict[str, pd.DataFrame], member: pd.DataFrame) -> dict[str, np.ndarray]:
    """The 36 facts by UTC day x coin, known at the end of that day; 32-bit like the research. D: close high low qv taker age fund oiv ls tta."""
    roll = lambda x, n: x.rolling(n, min_periods=max(2, int(.7 * n)) if n > 1 else 1).mean()
    C, qv, tk, oi, ls = D["close"], D["qv"], D["taker"], D["oiv"], D["ls"]
    r, med, net = C.pct_change(fill_method=None), qv.rolling(30, min_periods=15).median(), (2 * tk - 1) * qv
    vol, vol7 = r.rolling(30, min_periods=20).std(), r.rolling(7).std()
    F = {f"taker{n}": roll(tk, n) for n in (3, 7, 14, 28)} | {f"fund{n}": roll(D["fund"], n) for n in (1, 3, 7, 14)}
    F |= {f"buy_oi{n}": roll(net, n) / roll(oi, n) for n in (7, 28)} | {f"oi_chg{n}": oi / oi.shift(n) - 1 for n in (7, 30)}
    F |= {"crowd7": roll(ls, 7), "crowd_chg": ls / roll(ls, 30), "top7": roll(D["tta"], 7)}
    F |= {f"ret{n}": C.pct_change(n, fill_method=None) for n in (1, 3, 7, 14, 30, 90)}
    F |= {"high20": C / C.rolling(20).max(), "high90": C / C.rolling(90).max(), "vol30": vol, "vol7": vol7, "vol_ratio": vol7 / vol,
          "best30": r.rolling(30).max(), "skew30": r.rolling(30).skew(), "age": D["age"], "size": med, "vol_up": roll(qv, 7) / med,
          "oi_size": oi / med, "taker_chg": roll(tk, 7) - roll(tk, 28), "fund_chg": roll(D["fund"], 3) - roll(D["fund"], 14),
          "illiq": roll(r.abs() / qv.clip(lower=1), 30), "range7": roll((D["high"] - D["low"]) / C, 7)}
    return {k: (v.where(member) if k in FILED else v).replace([np.inf, -np.inf], np.nan).to_numpy("float32") for k, v in F.items()}


def universe(D: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The slice by day: the TOP coins of the calendar month before, old and liquid enough."""
    C, qv = D["close"], D["qv"]
    month = qv.fillna(0).groupby([qv.index.year * 12 + qv.index.month]).sum()
    before = month.shift(1).reindex(qv.index.year * 12 + qv.index.month).set_axis(qv.index)
    rank = before.where((before > 0) & C.notna()).rank(axis=1, ascending=False, method="first")
    return (rank <= TOP) & (D["age"] >= fb.MIN_AGE) & (qv.rolling(30, min_periods=15).median() >= fb.MIN_QV) & C.notna()


def _pct(x: Any, u: np.ndarray) -> np.ndarray:
    return pd.DataFrame(np.where(u, x, np.nan)).rank(axis=1, pct=True).to_numpy("float32")


def scores(F: dict[str, np.ndarray], u: np.ndarray, years: list[str]) -> list[np.ndarray]:
    """The 16 books' ranks on the last day, 0 (best short) to 1 (best long). Rows are the last MEAN days; each is ranked with its own year's choice."""
    if missing := sorted(set(years) - set(PICKS)):
        raise RuntimeError(f"no facts were chosen for {missing[0]}: run scripts/research/round22/wire_coin_pick_book.py")
    R = {k: np.nan_to_num(_pct(v, u) - .5) for k, v in F.items()}
    out = []
    for i in range(len(PICKS[years[-1]])):
        raw = np.full(u.shape, np.nan)
        for y in sorted(set(years)):
            v, d, total = PICKS[y][i], np.array([x == y for x in years]), 0
            for g in v["groups"]:
                s = sum(np.float64(sign) * R[k][d] for k, sign in g.items())  # 64-bit sums and 32-bit votes, as the lab's: rounding decides ties
                total = total + (np.nan_to_num(_pct(s, u[d]) - .5) if v["votes"] else s)
            raw[d] = np.where(u[d], total, np.nan)
        now = _pct(raw, u)
        mean = _pct(pd.DataFrame(np.where(u, now, np.nan)).rolling(MEAN, min_periods=1).mean().to_numpy(), u)
        out += [now[-1], _pct(now + mean, u)[-1]]
    return out


def slice_of(ranks: list[pd.Series], move: pd.Series, rule: dict[str, Any], bans: set[str], trading: set[str]) -> list[dict[str, Any]]:
    """The day's trades of all books together: coin, side, share of the slice, stop and target as shares of the entry price."""
    share: dict[tuple[str, str], float] = {}
    for p in ranks:
        p = p[move.reindex(p.index).notna()].dropna()
        if len(p) < MIN_COINS:
            raise RuntimeError(f"only {len(p)} coins could be ranked")
        for side, place in coin_rank.places(p, bans).items():
            names = [s for s in place.index[place <= SIDE] if s in trading and not (side == "long" and s in bans)]
            w = 1 / move[names].clip(lower=.05)
            for s, x in (w / w.sum() / 2 / len(ranks)).items():
                share[s, side] = share.get((s, side), 0.0) + float(x)
    level = {side: coin_rank.levels(move, side, rule) for side in ("long", "short")}
    return [{"sym": s, "side": side, "share": x, "stop": float(level[side][0][s]), "target": float(level[side][1][s])}
            for (s, side), x in sorted(share.items())]


# ── the day's picks ──
def panel(today: pd.Timestamp, coins: list[str]) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """(facts by closed day x coin, last month's top 100 on the last MEAN days). Files the other daily books keep, and what is missing in them."""
    end = time.monotonic() + SECONDS
    onboard = {s["symbol"]: s["onboardDate"] for s in cn.get("exchangeInfo")["symbols"]}
    long = ml.kept("days.parquet", ml.read_days, coins, ml.DAYS, today, end)
    days = pd.date_range(end=today - f2.DAY, periods=ml.DAYS, freq="D")
    D = {k: long.pivot(index="day", columns="sym", values=k).reindex(index=days).astype(float) for k in ml.BARS}
    close = D["close"]
    if (n := int(close.iloc[-1].reindex(coins).notna().sum())) < fb.MIN_COINS * len(coins):
        raise RuntimeError(f"closes of {days[-1]:%Y-%m-%d}: only {n} of {len(coins)} coins")
    D["age"] = ml.ages(close, onboard)
    D["fund"] = f2.funding(days[-(MEAN + 16):], max(end - time.monotonic(), 5)).reindex(index=days, columns=close.columns)
    rows, member = days[-MEAN:], pd.DataFrame(False, days, close.columns)
    for m in pd.date_range(rows[0].replace(day=1), rows[-1], freq="MS"):
        on = rows[(rows >= m) & (rows < m + pd.offsets.MonthBegin())]
        member.loc[on, member.columns.isin(bm.members(m))] = True
    member &= close.notna()
    pos = f2.positioning(member.iloc[-(MEAN + 32):], today, max(end - time.monotonic(), 5))
    return D | {k: pos[k].reindex(days) for k in ("oiv", "ls", "tta")}, member


def moves(close: pd.DataFrame) -> pd.Series:
    """The usual 7-day move of each coin. The slow part starts from the whole history the lab had and is carried on in `moves.json`."""
    path, rule = CACHE / "moves.json", coin_rank.rules(close.index[-1])
    past = json.loads((path if path.exists() else CONFIG / "coin_moves.json").read_text(encoding="utf-8"))
    if pd.Timestamp(past["day"], tz="UTC") < close.index[-1]:
        got = coin_rank.usual_move(close, rule["mix"], past)
        _save("moves.json", coin_rank.slow_sums(close, past))
        return got
    return coin_rank.usual_move(close, rule["mix"], past)


def _save(name: str, got: dict[str, Any]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, CACHE / name)


def banned(now: float, syms: set[str]) -> dict[str, str]:
    """{coin: why it may not be held long} among `syms`. Loan rates and unlock files are the ones round 21's do-not-hold list reads each day."""
    day, path = f"{cb._today(now):%Y-%m-%d}", CACHE / "unlocks.json"
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if known.get("day") != day:
        known = {"day": day, "grown": cb.unlocks(now, int(BAN["days"]))}
        _save("unlocks.json", known)
    cb.flags(now, sorted(syms))  # reads and keeps the loan rates that are still missing today
    rates = cb._load(cb._today(now))["borrow"]
    return {s: why for s in syms if (why := cb.why(rates.get(cb.bare(s), []), known["grown"].get(cb.bare(s)), BAN))}


def plan(now: float) -> dict[str, Any]:
    """The slice of this UTC day, from facts closed at its 00:00."""
    today = cb._today(now)
    coins = fb.coins()
    D, member = panel(today, coins)
    u, F = universe(D), facts(D, member)
    rows = D["close"].index[-MEAN:]
    names = D["close"].columns
    ranks = [pd.Series(x, names) for x in scores({k: v[-MEAN:] for k, v in F.items()}, u.loc[rows].to_numpy(), [str(d.year) for d in rows])]
    move, bans, asked = moves(D["close"]), {}, set()
    ranks = [p[move.notna()].dropna() for p in ranks]
    while new := {s for p in ranks for s in p[[c not in bans for c in p.index]].nlargest(SIDE + 2).index} - asked:
        bans |= banned(now, new)
        asked |= new
    return {"day": f"{today:%Y-%m-%d}", "bans": bans, "ranked": len(ranks[0]),
            "picks": slice_of(ranks, move, coin_rank.rules(rows[-1]), set(bans), set(coins))}


# ── the account ──
def side_cost(sym: str) -> float:
    return MEME if cn.meme(sym) else fb.side_cost(sym)


def bars(sym: str, first: int, hours: int) -> list[tuple[int, float, float, float]]:
    """(hour since 1970, open, high, low) of `hours` closed hours from `first` on."""
    got = _get(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1h", startTime=first * HOUR * 1000,
               endTime=(first + hours) * HOUR * 1000 - 1, limit=hours)
    return [(int(r[0]) // (HOUR * 1000), float(r[1]), float(r[2]), float(r[3])) for r in got]


def leaves(t: dict[str, Any], rows: list[tuple[int, float, float, float]]) -> tuple[int, float, str] | None:
    """(hour, price, why) of the first of `rows` in which a trade reached its stop or target; the stop counts first."""
    long = t["qty"] > 0
    for h, o, hi, lo in rows:
        if h < t["from"]:
            continue
        if lo <= t["stop"] if long else hi >= t["stop"]:
            return h, min(t["stop"], o) if long else max(t["stop"], o), "stop"
        if hi >= t["target"] if long else lo <= t["target"]:
            return h, max(t["target"], o) if long else min(t["target"], o), "target"
    return None


def touched(L: dict[str, Any], hour: int) -> list[str]:
    """Held coins that may have reached a level since the last look: one request for the whole market says which can be left out."""
    names = sorted({t["sym"] for t in L["trades"]})
    if hour - L["hour"] > 23:
        return names
    day = {r["symbol"]: (float(r["highPrice"]), float(r["lowPrice"])) for r in _get(f"{Binance.base}/fapi/v1/ticker/24hr")}
    near = lambda t, hi, lo: hi >= max(t["stop"], t["target"]) or lo <= min(t["stop"], t["target"])
    return sorted({t["sym"] for t in L["trades"] if t["sym"] not in day or near(t, *day[t["sym"]])})


def book(L: dict[str, Any], sym: str, dollars: float) -> None:
    L["equity"] += dollars
    L["coins"][sym] = L["coins"].get(sym, 0.0) + dollars


def hold(L: dict[str, Any], px: dict[str, float]) -> None:
    """`positions` = the sum of the open trades by coin."""
    qty: dict[str, float] = {}
    for t in L["trades"]:
        qty[t["sym"]] = qty.get(t["sym"], 0.0) + t["qty"]
    L["positions"] = {s: {"qty": q, "price": px[s], "weight": round(q * px[s] / L["equity"], 5)} for s, q in sorted(qty.items()) if abs(q * px[s]) > 1e-6}


def watch(L: dict[str, Any], now: float) -> dict[str, float]:
    """Mark the account, pay funding, and let out what reached its stop or target in the hours closed since the last look. Returns the prices."""
    px, hour = fb.prices(), int(now // HOUR)
    if L["trades"]:
        stamps = fb.paid(list(L["positions"]), L["last"], now)
        gone = {t["sym"] for t in L["trades"]} - set(px)  # delisted, or a list that came back short
        if gone and (back := sorted(gone & set(fb.coins()))):
            raise RuntimeError(f"no price for {', '.join(back[:5])}")
        px |= {s: p["price"] for s, p in L["positions"].items() if s not in px} | {t["sym"]: t["entry"] for t in L["trades"] if t["sym"] not in px | L["positions"]}
        fb.settle(L, px, stamps, now)
        first = max(L["hour"], hour - 1_500)  # the most bars one request gives
        rows = fb._many(lambda s: bars(s, first, hour - first), syms := [s for s in touched(L, hour) if s not in gone]) if hour > first else {}
        if hour > first and (late := [s for s in syms if not rows.get(s) or rows[s][-1][0] < hour - 1]):
            raise RuntimeError(f"hourly bars not read: {', '.join(late[:5])}")
        stay = []
        for t in L["trades"]:
            s = t["sym"]
            if (out := (hour - 1, px[s], "delisted") if s in gone else leaves(t, rows.get(s, []))) is None:
                stay.append(t)
                continue
            h, price, _ = out
            late = sum(float(r.get("markPrice") or px[s]) * float(r["fundingRate"]) for r in stamps.get(s, [])
                       if max(L["last"], (h + 1) * HOUR + LAG) < r["fundingTime"] / 1000 <= now)  # funding after it had left
            book(L, s, t["qty"] * (price - px[s] + late) - abs(t["qty"]) * price * side_cost(s))
        L["trades"] = stay
        hold(L, px)
    L["hour"], L["last"] = hour, now
    return px


def fill(L: dict[str, Any], now: float) -> None:
    """The day's change of slices: the oldest seventh leaves, the new one enters, and only the difference in each coin's units is traded."""
    px, day = watch(L, now), int(now // DAY)
    before = L["days"][-1]["equity"] if L["days"] else fb.EQUITY0
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
    had = {s: p["qty"] for s, p in L["positions"].items()}
    old, eq = len(L["trades"]), L["equity"]
    L["trades"] = [] if L["killed"] else [t for t in L["trades"] if day - t["day"] < SLICES]
    left, start = old - len(L["trades"]), int(now // HOUR) + (now % HOUR > 300)  # an entry late in an hour is watched from the next one
    for p in [] if L["killed"] else L["plan"]["picks"]:
        if p["sym"] not in px:
            continue
        side, price = 1 if p["side"] == "long" else -1, px[p["sym"]]
        L["trades"].append({"sym": p["sym"], "day": day, "t": now, "from": start, "entry": price, "qty": side * p["share"] * eq / SLICES / price,
                            "stop": price * (1 - side * p["stop"]), "target": price * (1 + side * p["target"])})
    hold(L, px)
    want, cost = {s: p["qty"] for s, p in L["positions"].items()}, 0.0
    for s in sorted({*had, *want}):
        c = abs(want.get(s, 0.0) - had.get(s, 0.0)) * px[s] * side_cost(s)
        cost += c
        book(L, s, -c)
    w = np.array([q * px[s] / eq for s, q in want.items()] or [0.0])
    L["since"], L["filled"] = L["since"] or now, day
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4), "cost": round(cost, 2), "left": left, "entered": len(L["trades"]) - old + left,
                      "longs": int((w > 0).sum()), "shorts": int((w < 0).sum()), "gross": round(float(np.abs(w).sum()), 4), "net": round(float(w.sum()), 4)})


# ── the clock ──
def due(L: dict[str, Any], now: float) -> list[Callable[[dict[str, Any], float], Any]]:
    """What has to be done now, in order."""
    if L["killed"] or now < L["next_try"]:
        return []
    day, at = int(now // DAY), now % DAY
    out: list[Callable[[dict[str, Any], float], Any]] = []
    if L["trades"] and int(now // HOUR) > L["hour"] and now % HOUR >= LAG:
        out.append(watch)
    if L["filled"] != day and at >= READY and (L["plan"] or {}).get("day") != f"{cb._today(now):%Y-%m-%d}":
        out.append(lambda L, now: L.update(plan=plan(now)))
    if L["filled"] != day and at >= FILL + LAG:
        out.append(fill)
    return out


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call. Each step is kept only when it worked, so a failed read leaves the ledger as it was."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        steps = due(L, now)
        if not steps or bot.lid_closed():
            return
        for step in steps:
            new = copy.deepcopy(L)
            try:
                step(new, now)
                new["error"], new["next_try"], L = None, 0.0, new
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("coin pick book failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
                break
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT}
