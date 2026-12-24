"""Discount Snapback on paper (round 19, wildcard lab): US closed-end funds that trade unusually far below their own value.

A closed-end fund publishes its net asset value (NAV) every evening. The rule, copied from the lab's cef_map, cef_model and
cef_up (tests/test_us_discount.py checks it against the lab's facts, forecasts and picks):
- Funds: the lab's 247 living funds with a daily NAV, median traded value over $0.5m, 120+ days of discount history and a
  discount or premium under 45%. DHY and IGR are left out, because Yahoo's adjusted prices for them are wrong.
- Each evening 18 facts per fund (discount against its own past and its ten closest funds, momentum, volume, volatility) go into two
  ridge and two boosted-tree forecasts of its return over the average fund. Their mean ranks the funds.
- Hold 10 funds in equal slots. Swap only when the forecast gain is over 2x the trading cost of both funds. Trade at the next close.
The forecasts were fitted once on data to 2026-12-21, the lab's January pick for 2027 (mix, 10 funds, lambda 2), and do not learn live:
`scripts/research/round19/wiring_us/fit_discount_2027.py` made them.

The reviewer: plan on about 23% a year, not 27%, because funds that died are missing; it is long the market and fell 51%; real
spreads decide the result (14% a year on a harsher estimate). So each order carries the bid and ask seen when it was made.

Two repairs of 25 December 2026 (round 22, `scripts/research/round22/paper_gap/report.md` 4 and 5). The NAVs arrive over the whole night
and morning, and the orders were made when a tenth had moved: the funds that still show yesterday's NAV are now read again every half
hour, and when one has moved the book decides again, until 15 minutes before the close. And a fund pays at least the 0.45% of spread Yahoo
showed for the first ten buys; the tested estimate was 0.21%. The choice of funds still weighs the tested estimate, as the rule does.
"""

from __future__ import annotations

import copy
import csv
import json
import logging
import time
from collections.abc import Iterable
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
MODEL = bot.ROOT / "config/round19/us_discount_2027.npz"
FUNDS = bot.ROOT / "config/round19/us_discount_funds.json"
CACHE = bot.ROOT / "data/cache/us_discount"  # spreads.json: the cost of tonight's orders; quotes.csv: bid and ask of every order;
#                                              waiting.json: the funds that still showed the day before's NAV at the last decision
K, LAM = 10, 2.0
HISTORY = 1300       # calendar days: 250 sessions of discounts against peers that need the 500 sessions before their quarter
NEED, MOVED = 0.95, 0.10  # share of funds that must have today's NAV, and whose NAV must differ from yesterday's, for a first decision
LOOK = 1800          # seconds between two looks at the NAVs that had not moved
WIDE = 0.0045        # the least spread charged: Yahoo's quotes for the ten buys of 22 December 2026, at 10:21 in New York. At noon on
#                      24 December the same ten showed 0.27%
RAW = ("dev60", "dev250", "pdev20", "pdev60", "pdev250", "disc", "plev", "chg1", "chg5")
Panel = dict[str, pd.DataFrame]


# ── the rule ──
def repair(close: pd.Series, nav: pd.DataFrame) -> pd.DataFrame:
    """Reverse splits: Yahoo rescales a fund's old prices but not its old NAVs."""
    q = (close / nav["close"]).reindex(close.index.intersection(nav.index))
    for t in q.index[45:-3][(q < 0.7 * q.shift(1)).to_numpy()[45:-3]]:
        a, b = q[:t].iloc[-46:-1].median(), q[t:].iloc[:20].median()
        k = round(a / b) if b > 0 else 1
        if k >= 2 and a > 1.5 and abs(a / b / k - 1) < 0.12:
            return nav.assign(**{c: nav[c].where(nav.index >= t, nav[c] * k) for c in ("close", "adj close")})
    return nav


def panel(prices: sb.Bars, navs: sb.Bars) -> Panel:
    """Days x funds: C, A, H, L, V close, adjusted close, high, low, volume; N, NA the NAV and the NAV with payouts."""
    cols = {"C": "close", "A": "adj close", "H": "high", "L": "low", "V": "volume"}
    both = sorted(set(prices) & set(navs))
    x = {k: pd.DataFrame({s: prices[s][c] for s in both}) for k, c in cols.items()}
    fixed = {s: repair(prices[s]["close"], navs[s]) for s in both}
    x |= {k: pd.DataFrame({s: fixed[s][c] for s in both}) for k, c in {"N": "close", "NA": "adj close"}.items()}
    days = x["C"].index[x["C"].notna().sum(axis=1) > 5]
    return {k: v.reindex(days) for k, v in x.items()}


def peers(m: pd.DataFrame, nr: pd.DataFrame) -> pd.DataFrame:
    """Mean of `m` over each fund's ten closest funds by NAV return in the past 500 sessions, renewed each quarter."""
    out = pd.DataFrame(np.nan, m.index, m.columns)
    quarter = m.index.to_period("Q")
    for p in quarter.unique():
        rows = np.where(quarter == p)[0]
        if rows[0] < 260:
            continue
        w = nr.iloc[max(0, rows[0] - 500):rows[0]]
        g = w.columns[w.notna().sum() > 200]
        c = w[g].rolling(3).sum().corr().to_numpy(copy=True)
        np.fill_diagonal(c, -9)
        top = np.argsort(-np.nan_to_num(c, nan=-9), 1)[:, :10]
        out.iloc[rows, m.columns.get_indexer(g)] = np.nanmean(m.iloc[rows][g].to_numpy()[:, top], 2)
    return out


def spreads(x: Panel) -> pd.DataFrame:
    """Abdi and Ranaldo's spread from close, high and low, 250-day mean; at least one cent, at most 2%."""
    mid, c = (np.log(x["H"].clip(lower=0.01)) + np.log(x["L"].clip(lower=0.01))) / 2, np.log(x["C"])
    s2 = (4 * (c - mid) * (c - mid.shift(-1))).shift(1)
    return np.sqrt(s2.rolling(250, min_periods=120).mean().clip(lower=0)).clip(lower=0.01 / x["C"], upper=0.02)


def facts(x: Panel, days: list[pd.Timestamp]) -> dict[pd.Timestamp, pd.DataFrame]:
    """The model's inputs for every eligible fund at the close of each day, plus `q`, the premium or discount itself."""
    c, a, n, na = x["C"], x["A"], x["N"].ffill(limit=5), x["NA"].ffill(limit=5)
    q = c / n - 1
    jump = (np.log(n).diff() - np.log(c).diff()).abs() > 0.25
    q = q.where(q.abs() < 0.45).mask(jump.rolling(250, min_periods=1).max() > 0)
    r = a.pct_change(fill_method=None).clip(-0.4, 0.4)
    usd = (c * x["V"]).rolling(60, min_periods=30).median()
    ok = (usd > 5e5) & q.notna() & (q.rolling(250, min_periods=120).count() >= 120)
    f = {f"z{k}": -(q - q.rolling(k, min_periods=int(k * 0.6)).mean()) / q.rolling(k, min_periods=int(k * 0.6)).std()
         for k in (60, 250)}
    f |= {"dev60": q.rolling(60, min_periods=40).mean() - q, "dev250": q.rolling(250, min_periods=150).mean() - q, "disc": -q,
          "chg1": q.shift(1) - q, "chg5": q.shift(5) - q, "rev5": -a.pct_change(5, fill_method=None),
          "navmom": na.pct_change(60, fill_method=None)}
    rq = q - peers(q, na.pct_change(fill_method=None).clip(-0.2, 0.2))
    f |= {f"pdev{k}": rq.rolling(k, min_periods=m).mean() - rq for k, m in ((20, 12), (60, 36), (250, 150))}
    f |= {"plev": -rq, "nav5": na.pct_change(5, fill_method=None), "vsp": np.log((c * x["V"]).rolling(5).mean() / usd),
          "vol": r.rolling(60).std(), "off_high": a / a.rolling(250, min_periods=120).max() - 1}
    f["dec_high"] = f["off_high"].mul(c.index.month == 12, axis=0)
    out = {}
    for d in days:
        row = pd.DataFrame({k: v.loc[d].where(ok.loc[d]) for k, v in f.items()})
        o = {f"r_{k}": row[k].rank(pct=True) - 0.5 for k in row} | {f"x_{k}": (row[k] - row[k].mean()).clip(-0.15, 0.15) for k in RAW}
        t = pd.DataFrame(o)[row["dev60"].notna()]
        out[d] = t.fillna(0).astype("float32").assign(q=q.loc[d])
    return out


@lru_cache(maxsize=1)
def model() -> dict[str, np.ndarray]:
    with np.load(MODEL) as z:
        return dict(z)


def forecast(f: pd.DataFrame) -> pd.Series:
    """The lab's mix: two ridge and two boosted-tree forecasts of the return over the average fund, averaged and times 1.2."""
    m = model()
    v, total = f[list(m["facts"])].to_numpy(), 0.0
    for t in ("C5", "C10"):
        total = total + ((v - m[f"lin_{t}_mean"]) / m[f"lin_{t}_sd"]) @ m[f"lin_{t}_w"]
        cut, feature, left, right = (m[f"lgb_{t}_{k}"] for k in ("cut", "feature", "left", "right"))
        at, rows = np.tile(m[f"lgb_{t}_roots"], (len(v), 1)), np.arange(len(v))[:, None]
        while (cut[at] < np.inf).any():                           # a leaf points at itself
            at = np.where(v[rows, feature[at]].astype(float) <= cut[at], left[at], right[at])
        total = total + m[f"lgb_{t}_value"][at].sum(axis=1)
    return pd.Series(total / 4 * 1.2, f.index)


def pick(s: pd.Series, spread: pd.Series, held: list[str]) -> tuple[list[str], list[str]]:
    """Funds to sell and to buy. A held fund stays unless a new one beats it by LAM times the cost of both."""
    f, cost = s.reindex(spread.index).fillna(-9), 0.0005 + spread / 2
    net = f + LAM * cost * np.where(f.index.isin(held), 1, -1)
    best = net.index[np.argsort(-net.to_numpy())[:K]]
    want = [i for i in best if f[i] > -9]
    return [i for i in held if i not in want], [i for i in want if i not in held]


# ── live data ──
def fetch(funds: list[str], session: pd.Timestamp) -> tuple[sb.Bars, sb.Bars]:
    """Prices and NAVs. A few NAVs are read first, so an evening when they are not out yet costs few requests."""
    start = session - pd.Timedelta(days=HISTORY)

    def get(syms: list[str]) -> sb.Bars:
        got = sb.yahoo(syms, start)
        if missing := [s for s in syms if s not in got]:
            got |= sb.yahoo(missing, start)
        return {s: f.loc[:session] for s, f in got.items()}

    def fresh(navs: sb.Bars, of: int) -> None:
        last = [f["close"].iloc[-2:] for f in navs.values() if len(f) > 1 and f.index[-1] == session]
        if len(last) < NEED * of:
            raise RuntimeError(f"only {len(last)} of {of} funds have their {session.date()} NAV")
        if sum(v.iloc[0] != v.iloc[1] for v in last) < MOVED * len(last):
            raise RuntimeError(f"the {session.date()} NAVs are the same as the day before, so not updated yet")

    fresh(get([f"X{s}X" for s in funds[::12]]), len(funds[::12]))
    navs = get([f"X{s}X" for s in funds])
    fresh(navs, len(funds))
    prices = get(funds)
    if sum(session in f.index for f in prices.values()) < NEED * len(funds):
        raise RuntimeError(f"too few funds have their {session.date()} price")
    return prices, {s[1:-1]: f for s, f in navs.items()}


def all_read(held: Iterable[str], close: pd.Series, nav: pd.Series) -> None:
    """A second look may not sell a fund only because Yahoo left it out of this read. In the evening it may: a fund that died must go."""
    if gone := sorted(s for s in held if pd.isna(close.get(s)) or pd.isna(nav.get(s))):
        raise RuntimeError(f"no price or NAV of {', '.join(gone)} in this read")


def quote(sym: str) -> dict[str, Any]:
    """Yahoo's bid and ask at this moment, or nothing. In the evening these are the last ones shown, not the closing auction."""
    import yfinance as yf

    try:
        i = yf.Ticker(sym).info
    except Exception as e:  # noqa: BLE001 - a missing quote must not stop the order
        log.warning("%s: no quote (%s)", sym, e)
        return {}
    bid, ask = i.get("bid") or 0, i.get("ask") or 0
    return {"bid": bid, "ask": ask, "quote_state": i.get("marketState")} if 0 < bid <= ask else {}


def decide(session: pd.Timestamp, ledger: dict[str, Any], second: bool = False) -> list[dict[str, Any]]:
    x = panel(*fetch(json.loads(FUNDS.read_text(encoding="utf-8")), session))
    if second:
        all_read(ledger["positions"], x["C"].loc[session], x["N"].loc[session])
    f = facts(x, [session])[session]
    s, sp = forecast(f), spreads(x).loc[session].fillna(0.004)
    held = ledger["positions"]
    sell, buy = pick(s, sp, list(held))
    money = ledger["cash"] if ledger["cash"] is not None else BOOK.equity0
    share = (money + sum(held[i]["qty"] * held[i]["price"] for i in sell)) / (ledger["equity"] or BOOK.equity0) / max(1, len(buy))
    usual = (x["C"] / x["N"].ffill(limit=5) - 1).tail(250).mean()

    def say(i: str) -> str:
        return f"forecast {s[i]:+.1%} over the average fund" if i in s.index else "no longer qualifies"

    out = [{"sym": i, "at": "close", "sell": 1.0, "why": f"a better fund took its place: {say(i)}" if i in s.index else say(i)}
           for i in sell]
    out += [{"sym": i, "at": "close", "buy": round(share, 5),
             "why": f"{f.q[i]:+.1%} from its value against {usual[i]:+.1%} usually; {say(i)}"} for i in buy]
    CACHE.mkdir(parents=True, exist_ok=True)
    now, log_file = datetime.now(UTC).isoformat(timespec="seconds"), CACHE / "quotes.csv"
    new = not log_file.exists()
    with log_file.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if new:
            w.writerow(["session", "read_utc", "sym", "side", "bid", "ask", "state", "spread_charged"])
        for o in out:
            o |= quote(o["sym"]) | {"spread_charged": round(2 * half(float(sp.get(o["sym"], 0.02))), 5)}
            w.writerow([session.date(), now, o["sym"], "sell" if "sell" in o else "buy", o.get("bid"), o.get("ask"),
                        o.get("quote_state"), o["spread_charged"]])
    (CACHE / "spreads.json").write_text(json.dumps(sp.round(6).to_dict()), encoding="utf-8")
    old = x["N"].diff().loc[session].eq(0) | x["N"].loc[session].isna()
    remember(CACHE, session, time.time(), sorted(old.index[old]))
    return out


def half(spread: float, least: float = WIDE) -> float:
    """What one side pays: half the tested estimate of the spread, or half of what was really seen when that is more. For us_shield.py too."""
    return max(least, spread) / 2


def slip(sym: str, price: float) -> float:
    """The spread estimated on the evening of the order. A fund that has lost its data pays the 2% cap."""
    return price * half(json.loads((CACHE / "spreads.json").read_text(encoding="utf-8")).get(sym, 0.02))


# ── late NAVs, for us_shield.py too: each module keeps its waiting.json in its own folder ──
def remember(folder: Path, session: pd.Timestamp, read: float, funds: list[str] | None) -> None:
    """`funds`: whose NAV repeated the day before at the last decision. None: not known, so the next look decides again."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "waiting.json").write_text(json.dumps({"session": session.date().isoformat(), "read": read, "funds": funds}), encoding="utf-8")


def waiting(folder: Path, session: pd.Timestamp) -> dict[str, Any]:
    try:
        got = json.loads((folder / "waiting.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        got = {}
    return got if got.get("session") == session.date().isoformat() else {"read": 0.0, "funds": None}


def moved(session: pd.Timestamp, funds: list[str]) -> list[str]:
    """Which of these funds have a new NAV for the session by now."""
    navs = {s[1:-1]: f["close"].loc[:session] for s, f in sb.yahoo([f"X{s}X" for s in funds], session - pd.Timedelta(days=10)).items()}
    return sorted(s for s, n in navs.items() if len(n) > 1 and n.index[-1] == session and n.iloc[-1] != n.iloc[-2])


def last_moment(session: pd.Timestamp) -> float:
    """15 minutes before the close that the orders of a session are for. After a holiday that is days later."""
    day = uf.after(session).date()
    return datetime.combine(day, sb.closing("us", day), uf.NY).timestamp() - 900


def arrived(folder: Path, session: pd.Timestamp, now: float) -> bool:
    """Is there a reason to decide the session again? One look every half hour at the funds that were late at the last decision."""
    W = waiting(folder, session)
    if now < W["read"] + LOOK or W["funds"] == []:
        return False
    remember(folder, session, now, W["funds"])  # first, so that a look that fails also waits half an hour
    if W["funds"] is None:
        return True
    late = moved(session, W["funds"])
    log.info("%s: late NAVs of %s", folder.name, ", ".join(late) or "no fund yet")
    return bool(late)


def again(now: float) -> None:
    """Decide the session's orders again when a late NAV has arrived. A failed look leaves the orders as they are and is tried again."""
    L = copy.deepcopy(sb.BLANK) | bot._read(BOOK.file, {})
    if not bot.settings()["running"] or L["killed"] or not L["made"] or bot.lid_closed():
        return
    session = pd.Timestamp(L["last"])  # the last one played; were its orders made that evening, or was it too late for them?
    ends = last_moment(session)
    if now >= ends or L["made"] < datetime.combine(session.date(), sb.closing("us", session.date()), uf.NY).timestamp():
        return
    try:
        if not arrived(CACHE, session, now):
            return
        new = decide(session, copy.deepcopy(L), second=True)
    except Exception:
        log.exception("%s: the late NAVs could not be read", BOOK.file)
        return
    if time.time() >= ends and now > time.time() - 86_400:  # the reading itself took past the last moment for orders
        return
    orders = [o for o in L["orders"] if o.get("waits") and o["sym"] not in {n["sym"] for n in new}] + new
    with bot._lock() as got:
        if got and copy.deepcopy(sb.BLANK) | bot._read(BOOK.file, {}) == L:
            bot._write(BOOK.file, L | {"orders": orders, "made": now})
        else:
            remember(CACHE, session, now, None)


BOOK = sb.Book(rule="us-discount-snapback", file="us_discount.json", venue="us", decide=decide, halt_pct=64, tier="WIN",
               tested={"year_pct": 26.7, "sharpe": 1.11, "max_drawdown_pct": 51.4, "window": "2006 to 2026-12-21"},
               equity0=100_000.0, ready=5.0, slip=slip, until="close")


def tick(now: float | None = None) -> None:
    sb.tick(BOOK, now)
    again(time.time() if now is None else now)


def status() -> dict[str, Any]:
    return sb.status(BOOK)
