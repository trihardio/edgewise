"""Winter Shield and Snapback Shield on paper (round 20, lab us_arb): Discount Snapback with less money in it when funds swing.

Both hold the same ten US closed-end funds that trade unusually far below their net asset value (NAV). The rule, copied from the
lab's cef, overlay, tilt, shield, rebal and winter2 (tests/test_us_shield.py checks it against the lab's scores, sizes and weights):
- Score = mean of three forecasts, each divided by its own spread, times the mean spread of the two models: four models mixed, a
  5-day ridge, and the plain gap (60-day mean discount less today's, less a fifth of today's, halved). The unit decides how much is
  traded: the reviewer's first one traded twice as much. Less 1% x (fund beta - 1) x the share of five warnings that are on.
- Ten slots, made equal again at the first close of each quarter. A fund is swapped when the gain in score is over twice the cost of
  both. Orders of one evening, filled at the next close.
- Size = 20% a year over the book's own recent volatility, never over 100%, moved only when off by a tenth. The rest earns bills.
- Winter Shield doubles that size for the days from 15 December to 15 February and pays bills + 1.5% on what it borrows.
The forecasts are the ones of round 19's reviewer, not those of `us_discount.py` (other facts, other fit). They and the choices of each
January are in config/round20/us_shield*, made by `scripts/research/round20/wire_us_shield.py`.

A new account buys the ten best funds of the evening and at once at the size of that day, so at double size inside the window. The
book's volatility before its first day is the lab's own book, carried on from 21 December 2026.
Yahoo gives many NAVs late. As in `us_discount.py`, and with its code, the funds that still show the day before's NAV are read again every
half hour, and when one has moved both accounts plan again, until 15 minutes before the close (25 December 2026, round 22). Since that
day a fund also pays at least the 0.33% of spread that Yahoo showed for these accounts' own first ten. The choice of funds and the slots
still use the tested estimate (0.44% on average for those ten), as the rule does.
The reviewer: plan on about 19% a year (Winter) and 13% (Snapback). Since 2023 little is left after SPY and HYG. Same bet as Discount Snapback.
`stock_book` cannot borrow or pay interest, so the trades and the loan are here; its marks, costs, dates and screen are used as they are.
"""

from __future__ import annotations

import copy
import csv
import json
import logging
import math
import time
from dataclasses import replace
from datetime import UTC, datetime
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_discount as ud
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round20"
QUOTES = bot.ROOT / "data/cache/us_shield/quotes.csv"  # bid and ask of every fund bought or left: the spread is the main risk to the result
LAM, FEE, FINANCING = 2.0, 0.0005, 0.015  # gain needed over the cost of both funds; commission a side; loan rate over bills
WIDE = 0.0033                             # the least spread a trade is charged: these accounts' own first ten funds, noon of 24 December 2026
MIN_TRADE = 0.001                         # of the account: smaller gaps to the wanted weight wait
STALE = 0.4                               # share of NAVs that repeat the day before; 95% of the 900 sessions to December 2026 stayed under it
KEEP = 160                                # daily returns of the fund book kept for its volatility
WARNINGS = ("SPY under 200 days", "funds under 100 days", "funds under 50 days", "HYG under 50 days", "funds swing")
Panel = dict[str, pd.DataFrame]


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads((CONFIG / "us_shield.json").read_text(encoding="utf-8"))


def choice(year: int) -> dict[str, Any]:
    """The January choice that rules this year; after the last one made, that one stays."""
    picks = config()["picks"]
    return picks[max((y for y in picks if int(y) <= year), default=min(picks))]


# ── the score ──
def repair(x: Panel) -> Panel:
    """Yahoo's splits, as the reviewer mends them. DHY and IGR: prices rescaled only from 2 January 2026 on. NAVs are never rescaled, so a
    fund that later merged its shares looks over 45% rich or cheap: its old NAVs are scaled instead."""
    x = x | {"nav": x["nav"].copy()}
    for s, f in {"DHY": 10, "IGR": 3}.items():
        if s not in x["close"]:
            continue
        c = x["close"][s].dropna()
        old, new = c[c.index < "2026-01-02"], c[c.index >= "2026-01-02"]
        if len(old) and len(new) and new.iloc[0] / old.iloc[-1] > f / 2:  # only while Yahoo still has it wrong
            for k in ("high", "low", "close", "volume"):
                x[k] = x[k].astype(float)  # a copy; Yahoo's volume is whole numbers, and pandas takes no decimals into those
                x[k].loc[x[k].index < "2026-01-02", s] *= 1 / f if k == "volume" else f
    for s in x["close"]:
        nav = x["nav"][s]

        def breaks(nav: pd.Series, s: str = s) -> tuple[pd.Series, pd.Series]:
            q = np.log(x["close"][s] / nav)
            return q, q[::-1].rolling(10, min_periods=5).median()[::-1] - q.shift(1).rolling(10, min_periods=5).median()

        q, j = breaks(nav)
        hit = j.abs() > 0.4
        while hit.any():  # the last break first, at the sharpest day of each cluster
            t = hit[hit].index[-1]
            t = j[hit].loc[t - pd.Timedelta(days=25):t].abs().idxmax()
            dq = q.diff().loc[t - pd.Timedelta(days=15):t + pd.Timedelta(days=15)]
            t = dq.abs().idxmax() if dq.notna().any() else t
            k = np.exp(-j[t])
            f = round(k) if k > 1 else 1 / round(1 / k)
            if f == 1 or abs(np.log(f / k)) > 0.12:
                hit.loc[t - pd.Timedelta(days=25):] = False
                continue
            nav = nav.where(nav.index >= t, nav * f)
            q, j = breaks(nav)
            hit = (j.abs() > 0.4) & (j.index < t)
        x["nav"][s] = nav
    return x


def base(x: Panel) -> Panel:
    """Daily returns with payouts, the discount, the funds that may be held, and the cost of a trade, one side."""
    c, n = x["close"], x["nav"]
    q = (c / n - 1).where(lambda v: v.abs() < 0.45)
    a = (1 + ((c + x["div"].fillna(0)) / c.shift() - 1).fillna(0)).cumprod().where(c.notna())
    usd = (c * x["volume"]).rolling(60, min_periods=40).median()
    ok = q.notna() & (usd > 5e5) & (q.notna().rolling(250, min_periods=1).sum() >= 120)
    return {"disc": q, "adj": a, "r": a.pct_change(fill_method=None), "elig": ok,
            "cost": FEE + ud.spreads({"C": c, "H": x["high"], "L": x["low"]}) / 2}


def facts(x: Panel, b: Panel) -> pd.DataFrame:
    """The reviewer's 17 facts of every fund at the last close of the panel."""
    disc, a, v = b["disc"], b["adj"], x["volume"]
    navr = ((x["nav"] + x["div"].fillna(0)) / x["nav"].shift() - 1).clip(-0.3, 0.3)
    dev = {w: disc - disc.rolling(w, min_periods=w // 2).mean() for w in (20, 60, 250)}
    f = {}
    for w in (60, 250):
        f |= {f"gap{w}": dev[w], f"z{w}": dev[w] / disc.rolling(w, min_periods=w // 2).std().clip(lower=0.002)}
    ln = np.log1p(navr)
    high = a / a.rolling(250, min_periods=120).max() - 1
    f |= {"disc": disc, "dd1": disc.diff(), "dd5": disc.diff(5), "pr5": a.pct_change(5, fill_method=None),
          "nr60": ln.rolling(60, min_periods=50).sum(), "nr5": ln.rolling(5, min_periods=4).sum(),
          "vs": np.log((v.rolling(5).mean() + 1) / (v.rolling(60).mean() + 1)), "vol": b["r"].rolling(60, min_periods=40).std(),
          "hi": high, "hidec": high * float(a.index[-1].month == 12)}
    out = pd.DataFrame({k: d.iloc[-1] for k, d in f.items()})
    # the ten closest funds by NAV return over the 250 sessions to the end of last month
    months = a.index.to_period("M")
    end = int(np.flatnonzero(months < months[-1])[-1])
    near = navr.iloc[max(0, end - 249):end + 1].corr(min_periods=100).to_numpy().copy()
    np.fill_diagonal(near, np.nan)
    near[np.isnan(near)] = -9
    top = np.argsort(-near, axis=1)[:, :10]
    real = np.take_along_axis(near, top, 1) > -9
    for w, d in dev.items():
        row = d.iloc[-1].to_numpy()
        out[f"peer{w}"] = row - pd.DataFrame(np.where(real, row[top], np.nan)).mean(axis=1).to_numpy()
    return out


@lru_cache(maxsize=2)
def model(year: int) -> dict[str, np.ndarray]:
    years = sorted(int(p.stem[-4:]) for p in CONFIG.glob("us_shield_2*.npz"))
    with np.load(CONFIG / f"us_shield_{max((y for y in years if y <= year), default=years[0])}.npz") as z:
        return dict(z)


def forecasts(f: pd.DataFrame, year: int) -> pd.DataFrame:
    """`mix`, the mean of two ridge and two boosted-tree forecasts of the return over the average fund, and `lin5`, the 5-day ridge alone.
    `f`: the facts of the funds that may be held."""
    m = model(year)
    f = f[list(m["facts"])]
    x = np.stack([f.rank(pct=True) - 0.5, (f - f.mean()).clip(-m["clip"], m["clip"], axis=1)], axis=2)
    v = np.nan_to_num(x.reshape(len(f), -1).astype("float32"))  # each fact as a rank, then as a distance to the mean
    out = {}
    for h in ("5", "10"):
        out[f"lin{h}"] = ((v - m[f"lin{h}_mean"]) / m[f"lin{h}_sd"]) @ m[f"lin{h}_w"]
        cut, feature, left, right = (m[f"lgb{h}_{k}"] for k in ("cut", "feature", "left", "right"))
        at, rows = np.tile(m[f"lgb{h}_roots"], (len(v), 1)), np.arange(len(v))[:, None]
        while (cut[at] < np.inf).any():  # a leaf points at itself
            at = np.where(v[rows, feature[at]].astype(float) <= cut[at], left[at], right[at])
        out[f"lgb{h}"] = m[f"lgb{h}_value"][at].sum(axis=1)
    return pd.DataFrame({"mix": sum(out.values()) / 4, "lin5": out["lin5"]}, f.index)


def average(b: Panel) -> pd.Series:
    """The average fund: each day's mean return of the funds that could be held two sessions before."""
    return b["r"].fillna(0).where(b["elig"].shift(2, fill_value=False)).mean(axis=1).fillna(0)


def warnings(avg: pd.Series, spy: pd.Series, hyg: pd.Series) -> pd.DataFrame:
    """Which of the five warnings are on, by day. A day carries those of the evening before."""
    def level(r: pd.Series) -> pd.Series:
        return (1 + r.fillna(0)).cumprod()

    s, a, h = (level(p.reindex(avg.index).ffill(limit=3).pct_change(fill_method=None)) if p is not avg else level(p) for p in (spy, avg, hyg))
    vol = avg.rolling(20).std()
    on = [s < s.rolling(200).mean(), a < a.rolling(100).mean(), a < a.rolling(50).mean(), h < h.rolling(50).mean(),
          vol > vol.rolling(500, min_periods=250).quantile(0.8)]
    return pd.concat(on, axis=1, keys=WARNINGS).shift(1, fill_value=False)


def betas(r: pd.DataFrame, avg: pd.Series) -> pd.Series:
    """Each fund's beta to the average fund, pulled a third of the way to 1: 3-day returns of the 250 sessions before the last."""
    a, f = avg.rolling(3).sum().iloc[-251:-1], r.fillna(0).rolling(3).sum().iloc[-251:-1]
    return ((f.mul(a, axis=0).mean() - f.mean() * a.mean()) / a.var() * 0.7 + 0.3).clip(0, 2.5)


def combine(f: pd.DataFrame, gap: pd.Series, beta: pd.Series, warned: float, tilt: float) -> pd.Series:
    """One score a fund, in the lab's unit: the mean spread of the two model forecasts."""
    mix, lin, plain = config()["scale"]
    s = (f["mix"] / mix + f["lin5"] / lin + gap / 2 / plain) / 3 * (mix + lin) / 2
    return s - (beta.reindex(s.index) - 1).fillna(0) * warned * tilt


def score(x: Panel, spy: pd.Series, hyg: pd.Series) -> dict[str, Any]:
    """The evening's view from a mended panel: score, cost and discount of every fund, and the warnings that count."""
    b, day = base(x), x["close"].index[-1]
    ok, disc, avg = b["elig"].iloc[-1], b["disc"], average(b)
    if not ok.any():
        raise RuntimeError(f"no fund qualifies on {day.date()}")
    w = warnings(avg, spy, hyg).iloc[-1]
    gap = disc.tail(60).mean().where(disc.tail(60).count() >= 40) - 1.2 * disc.iloc[-1]
    s = combine(forecasts(facts(x, b)[ok], day.year), gap[ok], betas(b["r"], avg), float(w.mean()), choice(day.year)["tilt"])
    return {"score": s.dropna(), "cost": b["cost"].iloc[-1].dropna(), "disc": disc.iloc[-1], "usual": disc.tail(250).mean(),
            "warned": [k for k in WARNINGS if w[k]]}


# ── the book ──
def choose(s: pd.Series, cost: pd.Series, held: list[str | None]) -> list[list[Any]]:
    """Tonight's swaps: [slot, new fund, cost of both as a share of the slot]. The weakest slot gets the best new fund first."""
    f = s[s.index.isin(cost.index)]
    new = [i for i in f.index[np.argsort(-f.to_numpy())] if i not in held][:len(held)]
    out: list[list[Any]] = []
    for k in sorted(range(len(held)), key=lambda k: f.get(held[k], -math.inf)):
        if not new:
            break
        old = held[k]
        fee = (cost.get(old, 0.01) if old else 0.0) + cost[new[0]]
        if old not in f.index or f[new[0]] - f[old] > LAM * fee:
            out.append([k, new.pop(0), float(fee)])
    return out


def turn(slots: list[list[Any]], plan: dict[str, Any] | None, r: dict[str, float]) -> float:
    """One session of the ten slots, changed in place: they earn, then at the close come the swaps and the quarter's evening out. Returns the
    book's return after costs, before any sizing. A slot is [fund, value]."""
    before = sum(v for _, v in slots)
    for s in slots:
        s[1] *= 1 + r.get(s[0], 0.0)
    if plan:
        for k, fund, fee in plan["moves"]:
            slots[k] = [fund, slots[k][1] * (1 - fee)]
        if plan["level"]:
            mean = sum(v for _, v in slots) / len(slots)
            fee = sum(abs(v - mean) * plan["cost"][s] for s, v in slots if s)
            for s in slots:
                s[1] = mean - fee / len(slots)
    return sum(v for _, v in slots) / before - 1


def size(returns: list[float], held: float, target: float) -> float:
    """The share of the account in funds: the larger of the 40-day and the 8-day half-life volatility decides, moved when off by a tenth."""
    y = pd.Series(returns) ** 2
    vol = math.sqrt(252 * max(y.tail(40).mean(), y.ewm(halflife=8).mean().iloc[-1]))
    s = min(1.0, target / vol)
    return s if abs(s / held - 1) > 0.1 else held


def in_window(day: pd.Timestamp) -> bool:
    """Is the return of this day doubled? So the double size is bought at the close before the window and left at its last close."""
    c, md = choice(day.year), day.month * 100 + day.day
    return md >= c["start"] or md <= c["end"]


# ── live data ──
def panel(prices: sb.Bars, navs: sb.Bars) -> Panel:
    """Days x funds. A NAV that is late tonight counts as the last one of the week; older gaps stay gaps, as in the test. Only a day whose NAVs
    Yahoo lost altogether (22 December 2026) takes the day before: that came closer to the true scores than a gap (0.995 against 0.991)."""
    both = [s for s in prices if s in navs]
    x = {k: pd.DataFrame({s: prices[s][k] for s in both}) for k in ("high", "low", "close", "volume", "div")}
    days = x["close"].index[x["close"].notna().sum(axis=1) > 5]
    x["nav"] = pd.DataFrame({s: navs[s]["close"] for s in both})
    x = {k: v.reindex(days) for k, v in x.items()}
    x["nav"].iloc[-1] = x["nav"].tail(6).ffill().iloc[-1]
    lost = x["nav"].notna().sum(axis=1) < 0.5 * x["close"].notna().sum(axis=1)
    x["nav"].loc[lost] = x["nav"].ffill(limit=1).loc[lost]
    return x


@lru_cache(maxsize=1)
def read(session: pd.Timestamp) -> dict[str, Any]:
    """The evening's scores, once for both accounts. Yahoo corrects many NAVs only in the hours after the close: 55 of 252 still repeated the
    day before after 15 hours on 22 December 2026. So a night with too many repeats waits until New York opens; then it is taken as it is."""
    x = panel(*ud.fetch(config()["funds"], session))
    same = float((x["nav"].iloc[-1] == x["nav"].iloc[-2]).mean())
    if same > STALE and time.time() < sb.next_open(replace(WINTER, until="open"), session):
        raise RuntimeError(f"{same:.0%} of the {session.date()} NAVs repeat the day before, so not updated yet")
    etf = sb.yahoo(["SPY", "HYG"], x["close"].index[0])
    if late := [s for s in ("SPY", "HYG") if s not in etf or session not in etf[s].index]:
        raise RuntimeError(f"no {session.date()} bar for {', '.join(late)}")
    old = x["nav"].iloc[-1] == x["nav"].iloc[-2]
    ud.remember(QUOTES.parent, session, time.time(), sorted(old.index[old]))
    return score(repair(x), *(etf[s]["adj close"].loc[:session] for s in ("SPY", "HYG"))) | {
        "repeated": round(same, 3), "last": (x["close"].iloc[-1], x["nav"].iloc[-1])}


@lru_cache(maxsize=64)
def quote(sym: str, session: pd.Timestamp, side: str) -> dict[str, Any]:
    """The bid and ask of the evening, logged once for both accounts."""
    q = ud.quote(sym)
    QUOTES.parent.mkdir(parents=True, exist_ok=True)
    new = not QUOTES.exists()
    with QUOTES.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new:
            w.writerow(["session", "read_utc", "sym", "side", "bid", "ask", "state", "spread_charged"])
        w.writerow([session.date(), datetime.now(UTC).isoformat(timespec="seconds"), sym, side, q.get("bid"), q.get("ask"),
                    q.get("quote_state"), round(2 * half(float(read(session)["cost"].get(sym, 0.01))), 5)])
    return q


def half(cost: float) -> float:
    """The spread one side really pays, from the tested cost of a trade (commission and half the estimated spread)."""
    return ud.half(2 * (cost - FEE), WIDE)


# ── the account ──
def weights(L: dict[str, Any], slots: list[list[Any]]) -> dict[str, float]:
    """What each fund should be of the account: its share of the slots times the size, doubled in the window."""
    total = sum(v for _, v in slots)
    return {s: v / total * L["plan"]["size"] * L["plan"]["times"] for s, v in slots if s}


def decide(b: sb.Book, L: dict[str, Any], session: pd.Timestamp) -> None:
    """Tomorrow's swaps and size, kept in the ledger as `plan`; `orders` shows them with today's weights."""
    e, nxt = read(session), uf.after(session)
    held = [s for s, _ in L["slots"]]
    moves = choose(e["score"], e["cost"], held)
    for k, fund, _ in moves:
        held[k] = fund
    L["size"] = size(L["returns"], L["size"], choice(session.year)["volatility"])
    level, q = bool(L["plan"] and L["plan"]["level"]), str(nxt.to_period("Q"))  # a second plan for the same close evens out as the first did
    if q != L["quarter"]:
        level, L["quarter"] = L["quarter"] is not None, q
    double = b is WINTER and in_window(uf.after(nxt))
    names = {s for s in (*held, *L["positions"]) if s}
    L["plan"] = {"moves": moves, "level": level, "size": L["size"], "times": choice(uf.after(nxt).year)["times"] if double else 1.0,
                 "cost": {s: float(e["cost"].get(s, 0.01)) for s in sorted(names)}, "warned": e["warned"], "repeated": e["repeated"]}
    L["cost"] = L["plan"]["cost"]  # kept after the plan is done: a stop sells on an evening without one
    slots = copy.deepcopy(L["slots"])
    turn(slots, L["plan"], {})
    to, new = weights(L, slots), {m[1] for m in moves}
    how = f"{L['size']:.0%} of the money{', doubled for the winter' if double else ''}, a tenth a fund"

    def say(s: str) -> str:
        if s not in e["score"].index:
            return "no longer qualifies"
        return f"{e['disc'][s]:+.1%} from its value against {e['usual'][s]:+.1%} usually; score {100 * e['score'][s]:+.2f}"

    L["orders"] = [{"sym": s, "at": "close", "sell": 1.0, "why": f"a better fund took its place: {say(s)}" if s in e["score"].index else say(s)}
                   | quote(s, session, "sell") for s in L["positions"] if s not in to]
    L["orders"] += [{"sym": s, "at": "close", "to": round(w, 4), "why": say(s) if s in new else f"kept at its share: {how}"}
                    | (quote(s, session, "buy") if s in new else {}) for s, w in to.items()]


def trade(b: sb.Book, L: dict[str, Any], bars: dict[str, pd.Series], day: str, to: dict[str, float]) -> None:
    """Bring every fund to its weight at the close, sales first. What cannot trade today is in tomorrow's plan again."""
    worth, jobs = L["equity"], []
    for s in sorted({*L["positions"], *to}):
        bar, held = bars.get(s), L["positions"].get(s, {}).get("qty", 0.0)
        if bar is None or not bar["volume"] > 0:
            continue
        px = float(bar["close"])
        gap = to.get(s, 0.0) * worth - held * px
        if s not in to or abs(gap) >= MIN_TRADE * worth:
            jobs.append((s, px, gap, held))
    for s, px, gap, held in jobs:
        qty = held if s not in to else min(held, math.floor(-gap / px)) if gap < 0 else 0.0
        if qty > 0:
            sb._sell(b, L, s, qty, px, day, "stop rule" if L["killed"] else "a better fund took its place")
    line = max(0.0, sum(to.values()) - 1) * 1.01 * worth  # the loan this size needs, and its costs; `_buy` spends only what is there
    L["cash"] += line
    for s, px, gap, _ in jobs:
        if gap > 0 and s in to and sb._buy(b, L, s, gap, px, day):
            L["positions"][s].setdefault("open", px)
    L["cash"] -= line


def play(b: sb.Book, L: dict[str, Any], bars: dict[str, pd.Series], bill: float, day: str) -> None:
    """One session on real bars: the night's interest, splits and payouts, the slots, then the trades of the plan at the close."""
    before, plan, stopped = L["equity"], L["plan"], L["killed"]
    L["cash"] *= 1 + (bill + (FINANCING if L["cash"] < 0 else 0.0)) / 252
    L["orders"] = []
    sb.play(b, L, bars, day)  # without orders: it cannot borrow
    L["returns"] = [*L["returns"], turn(L["slots"], plan, growth(bars))][-KEEP:]
    if plan or stopped:
        book = replace(b, slip=lambda s, price: price * half(L["cost"].get(s, 0.01)))
        trade(book, L, bars, day, {} if stopped else weights(L, L["slots"]))
        for s, p in L["positions"].items():
            p["price"] = float(bars[s]["close"]) if s in bars else p["price"]
        L["equity"] = L["cash"] + sum(p["qty"] * p["price"] for p in L["positions"].values())
        for p in L["positions"].values():
            p["weight"] = round(p["qty"] * p["price"] / L["equity"], 4)
    L["days"][-1] |= {"equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4), "names": len(L["positions"]),
                      "invested": round(1 - L["cash"] / L["equity"], 4)}
    L["plan"] = None


def growth(bars: dict[str, pd.Series]) -> dict[str, float]:
    r = {s: (float(x["close"]) + float(x.get("div") or 0)) / float(x["prev"]) - 1 for s, x in bars.items() if s not in ("SPY", "^IRX")}
    return {s: v for s, v in r.items() if math.isfinite(v)}


def advance(b: sb.Book, L: dict[str, Any], now: float) -> None:
    """Play every new session, then plan the next close while it is still ahead. Before the first trade only the lab's book moves on."""
    due = sb.session_due(b, now)
    if L["cash"] is None:
        seed = config()["seed"]
        L["cash"] = L["equity"] = L["peak"] = b.equity0
        L |= {"slots": [[s, w] for s, w in seed["hold"].items()], "returns": seed["returns"], "size": seed["size"], "seen": seed["day"]}
    seen = pd.Timestamp(L["seen"])
    names = {s for s, _ in L["slots"] if s} | set(L["positions"]) | {m[1] for m in (L["plan"] or {}).get("moves", [])}
    frames = sb.yahoo(["SPY", "^IRX", *sorted(names)], seen)
    if "SPY" not in frames or "^IRX" not in frames:
        raise RuntimeError("no SPY or T-bill bars, so the session list or the interest is unknown")
    days, bills = frames["SPY"].index, frames["^IRX"]["close"] / 100
    for d in days[(days > seen) & (days <= due)]:
        today = {s: f.loc[d] for s, f in frames.items() if d in f.index}
        if len(missing := names - set(today)) > 0.2 * max(len(names), 5):
            raise RuntimeError(f"no {d.date()} bars for {', '.join(sorted(missing)[:5])}")
        if L["since"]:
            play(b, L, today, float(bills[bills.index < d].iloc[-1]), str(d.date()))
        else:
            L["size"] = size(L["returns"], L["size"], choice(d.year)["volatility"])
            L["returns"] = [*L["returns"], turn(L["slots"], None, growth(today))][-KEEP:]
        L["seen"] = str(d.date())
    opens = sb.next_open(b, due)
    if due not in days and due in uf.sessions() and now < opens:
        raise RuntimeError(f"no bar for {due.date()} yet")
    L["checked"] = str(due.date())
    if due not in days:  # a holiday: the plan stays for the next session
        return
    if L["killed"]:
        L["orders"] = [{"sym": s, "at": "close", "sell": 1.0, "why": "stop rule"} for s in L["positions"]]
        return
    if now >= opens:
        L["late"] += 1
        return
    if not L["since"]:
        L |= {"slots": [[None, 1.0] for _ in range(choice(due.year)["funds"])], "last": str(due.date()), "since": now}
    decide(b, L, due)
    if time.time() >= opens and now > time.time() - 86_400:  # the Mac slept through it: too late for this close
        L |= {"late": L["late"] + 1, "plan": None, "orders": []}
    L["made"] = now


BLANK = sb.BLANK | {"slots": [], "returns": [], "size": 1.0, "quarter": None, "plan": None, "cost": {}, "seen": None}


def _book(rule: str, file: str, **tested: float) -> sb.Book:
    return sb.Book(rule=rule, file=file, venue="us", decide=lambda session, ledger: [], tier="WIN", equity0=100_000.0, ready=5.0, until="close",
                   halt_pct=27, tested=tested | {"max_drawdown_pct": 21.3, "window": "2006 to 2026-12-21"})  # 1.25 x 21.3, as in round 19


WINTER = _book("us-winter-shield", "us_winter_shield.json", year_pct=22.3, sharpe=1.86)
SNAPBACK = _book("us-snapback-shield", "us_snapback_shield.json", year_pct=16.1, sharpe=1.64)
BOOKS = (WINTER, SNAPBACK)


def tick(now: float | None = None) -> None:
    """`stock_book.tick` with this module's own accounts."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    for b in BOOKS:
        old = copy.deepcopy(BLANK) | bot._read(b.file, {})
        if sb.L_done(old) or t < old["next_try"] or old["checked"] == str(sb.session_due(b, t).date()) or bot.lid_closed():
            continue
        new = copy.deepcopy(old)
        try:
            advance(b, new, t)
            new["error"], new["next_try"] = None, 0.0
        except Exception as e:  # shown on the ledger and tried again; the account stays as it was
            log.exception("%s paper job failed", b.file)
            new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
        with bot._lock() as got:
            if got and copy.deepcopy(BLANK) | bot._read(b.file, {}) == old:
                bot._write(b.file, new)
    again(t)


def again(now: float) -> None:
    """Plan the next close again when a late NAV has arrived. A failed look leaves both plans as they are and is tried again."""
    old = [(b, copy.deepcopy(BLANK) | bot._read(b.file, {})) for b in BOOKS]
    old = [(b, L) for b, L in old if L["plan"] and not L["killed"]]
    if not old or bot.lid_closed():
        return
    session = pd.Timestamp(max(L["seen"] for _, L in old))
    ends = ud.last_moment(session)
    old = [(b, L) for b, L in old if pd.Timestamp(L["seen"]) == session]
    if now >= ends:
        return
    try:
        if not ud.arrived(QUOTES.parent, session, now):
            return
        read.cache_clear()
        quote.cache_clear()
        new = [(b, copy.deepcopy(L)) for b, L in old]  # not the Book: `decide` asks whether it is WINTER itself
        for b, L in new:
            ud.all_read({s for s, _ in L["slots"] if s} | set(L["positions"]), *read(session)["last"])
            decide(b, L, session)
    except Exception:
        log.exception("the Shields: the late NAVs could not be read")
        return
    if time.time() >= ends and now > time.time() - 86_400:  # the reading itself took past the last moment for orders
        return
    for (b, L), (_, was) in zip(new, old, strict=True):
        with bot._lock() as got:
            if got and copy.deepcopy(BLANK) | bot._read(b.file, {}) == was:
                bot._write(b.file, L | {"made": now})
            else:
                ud.remember(QUOTES.parent, session, now, None)


def status() -> list[dict[str, Any]]:
    return [sb.status(b) for b in BOOKS]
