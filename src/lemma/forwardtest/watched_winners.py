"""Watched Winners on paper (round 20, lab attention, as rebuilt by its reviewer): IDX stocks, coins and US stocks that
are winning while more people look them up on Wikipedia. One account, three parts.

- IDX: a close at a 50 or 250-day high, or a jump of 2.5 standard deviations, with attention in the top 20 or 40% of
  the liquid stocks that have an article. Five versions, each a Rp 100m account of 5 or 10 slots that never resets.
  `voters` plays them on real bars; the account holds their mean and trades at the same opening as they do.
- Coins: Binance perps with an article, the same triggers on 20 or 50 days, held 3 to 14 days, at most 10 or 20% each,
  traded at 00:02 UTC.
- US: past winners above $1bn, of those the third or fifth with the fastest growing views, in daily parts held 5 to 63
  days, next open.
- Attention, as logs: last 3 days against the same weekdays of 8 weeks (a3), 28 days against the 84 before (a28), 28
  days against a year ago (yoy28), and the mean of their ranks (mix). Raw counts, as the reviewer took them: the lab
  also smoothed thin articles, which gave more.
- Each January every market takes the five versions with the best Sharpe on all earlier days. Each month the money is
  split by the inverse of each part's volatility over 126 days, 0.1% charged on what moves.

One account, because the split, the stop level and the figure without attention exist only for the three together.
Each part keeps its own books at full size in its own money (Rp 500m, $1m, $100,000) with real prices and costs; the
account holds a share of each. So rupiah and dollar returns are added as they are, as in the test: a free currency
hedge. Counted in dollars the reviewer had 15.4% instead of 16.8%.

Attention added little in the review: the same books without it made about 16% a year. So the ledger also carries
`plain`: the same rules, menus, costs and January choice without the attention step, next to `model`, the tested
arithmetic with it. Their difference is what attention earns.

Page views are Wikimedia's official daily counts, which come out after the UTC day: every market reads the day before,
at the earliest (the reviewer, all views a day late: 17.0% a year, Sharpe 1.10, fall 17.3%). A reader without contact
details may ask 10 times a minute, so the 480 articles of a day (IDX 130, coins 60, US 290) take about an hour, a few
at each tick. Korea is out, as in the claim. Lists, choices and the start state are made by
`scripts/research/round20/wire_watched_winners.py`.
"""

from __future__ import annotations

import contextlib
import copy
import json
import logging
import os
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import UTC, datetime
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.data.snapshot import idx_tick
from lemma.forwardtest import bot, idx_panel
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import stock_book as sb
from lemma.screener.crypto import Binance

log = logging.getLogger(__name__)
RULE, FILE, TIER = "watched-winners", "watched_winners.json", "WIN"
VENUE = "mixed"
EQUITY0, HALT = 100_000.0, 21.0  # stop: 1.25 x the reviewer's worst fall. Frozen 2026-12-24
TESTED = {
    "year_pct": 16.8,
    "sharpe": 1.17,
    "max_drawdown_pct": 16.7,
    "window": "2019-04 to 2026-12",
    "note": "The reviewer expects about 14% a year. The same book without Wikipedia made about 16%, so attention "
    "itself adds little. The coin part is close to the coin rotation of round 19 (0.73 weekly)",
}
MARKETS = ("idx", "coin", "us")
FEE, LOOK, LEAST = 1e-3, 126, 60  # the split between markets: cost of money moved, days of volatility, fewest days
CONFIG, CACHE = bot.ROOT / "config/round20", bot.ROOT / "data/cache/watched_winners"
API = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{wiki}.wikipedia/all-access/user/{title}/daily/{a}/{b}"
AGENT = {"User-Agent": "paper-research-reader"}
A_MINUTE = 9  # Wikimedia allows 10 a minute to a reader without contact details
BUSY = ("en:Bitcoin", "id:Indonesia")  # read every day by many: when both have a day, it has been counted
HISTORY = 412  # days of views: a year, 28 days, and room for a late day and the coins' last signals
STALE, PATIENCE = (
    3,
    3600,
)  # oldest day of views used, in days before the usual one; seconds without a new article before it is an error
DAY = pd.Timedelta(days=1)
VOTER_CASH, BAND = 1e8, 0.01  # the IDX part trades a name when it is off by more than half a slot of one version in ten
IDX_DAYS, US_DAYS, COIN_DAYS = 400, 400, 130  # sessions, calendar days on top of a year, days
GONE = 10  # sessions without a bar before a US holding is booked out at its last price, as in the test
US_COVER = 0.95
PART = 300  # US names a look: Yahoo takes about 40 seconds for them, and every other book waits meanwhile
Rows = dict[str, Any]


@lru_cache(maxsize=1)
def config() -> Rows:
    """`articles` by market, and `picks` by year and book ("watched", "plain")."""
    return json.loads((CONFIG / "watched_winners.json").read_text(encoding="utf-8"))


def pick_year(year: int) -> str:
    """The January choice that rules this year; after the last one made, that one stays."""
    picks = config()["picks"]
    return picks and max((y for y in picks if int(y) <= year), default=min(picks))


def running(day: pd.Timestamp) -> list[str]:
    """The choices to keep playing: this year's, and those already made for later."""
    return sorted({pick_year(day.year)} | {y for y in config()["picks"] if int(y) > day.year})


def versions(market: str, day: pd.Timestamp) -> list[str]:
    return sorted(
        {v for y in running(day) for book in ("watched", "plain") for v in config()["picks"][y][book][market]}
    )


# ── page views ──
_calls: list[float] = []  # when the last requests went out
_counted: tuple[float, pd.Timestamp] | None = None  # (asked at, newest day counted)
_work: dict[str, Rows] = {}  # by market: the session being prepared, while its bars and articles are read


def _room() -> bool:
    now = time.time()
    _calls[:] = [t for t in _calls if now - t < 60]
    return len(_calls) < A_MINUTE


def _ask(article: str, a: pd.Timestamp, b: pd.Timestamp) -> dict[str, int] | None:
    """Views by day. A day without a reader is left out by the source, and a range without any is a 404. None: told to
    slow down."""
    wiki, title = article.split(":", 1)
    url = API.format(
        wiki=wiki, title=urllib.parse.quote(title.replace(" ", "_"), safe=""), a=f"{a:%Y%m%d}", b=f"{b:%Y%m%d}"
    )
    _calls.append(time.time())
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=20) as r:
            items = json.load(r)["items"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        if e.code == 429:
            _calls[:] = [time.time()] * A_MINUTE
            return None
        raise
    return {f"{i['timestamp'][:4]}-{i['timestamp'][4:6]}-{i['timestamp'][6:8]}": int(i["views"]) for i in items}


def newest() -> pd.Timestamp | None:
    """The last day Wikimedia has counted; None when it cannot be asked right now."""
    global _counted
    today = pd.Timestamp(time.time(), unit="s").floor("D")
    if _counted and (_counted[1] == today - DAY or time.time() - _counted[0] < 1200):
        return _counted[1]
    if len(_calls) > A_MINUTE - len(BUSY) and not _room():
        return None
    got = [_ask(a, today - 6 * DAY, today) for a in BUSY]
    if None in got:
        return None
    both = set(got[0]) & set(got[1])
    if not both:
        raise RuntimeError("Wikimedia gave no page views for the last days")
    _counted = (time.time(), pd.Timestamp(max(both)))
    return _counted[1]


@contextlib.contextmanager
def _db() -> Iterator[sqlite3.Connection]:
    CACHE.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(CACHE / "views.sqlite")
    try:
        con.execute(
            "create table if not exists views(article text, day text, n integer, primary key(article, day))"
            " without rowid"
        )
        con.execute("create table if not exists upto(article text primary key, day text)")
        yield con
        con.commit()
    finally:
        con.close()


def read(articles: list[str], day: pd.Timestamp) -> int:
    """Fill the cache up to `day` as far as the limit allows, one request at a time; returns how many articles are
    still missing."""
    with _db() as con:
        have = dict(con.execute("select article, day from upto"))
        todo = [a for a in articles if have.get(a, "") < f"{day:%Y-%m-%d}"]
        left = len(todo)
        for a in todo:
            if not _room():
                break
            first = max(
                day - (HISTORY - 1) * DAY, pd.Timestamp(have[a]) - DAY if a in have else pd.Timestamp(0)
            )  # two known days again: a miss heals
            got = _ask(a, first, day)
            if got is None:
                break
            con.executemany("insert or replace into views values (?, ?, ?)", [(a, d, n) for d, n in got.items()])
            con.execute("insert or replace into upto values (?, ?)", (a, f"{day:%Y-%m-%d}"))
            con.commit()
            left -= 1
    return left


def counts(names: dict[str, Rows], day: pd.Timestamp) -> pd.DataFrame:
    """Views by calendar day x name, up to `day`. Zero on days without a reader, unknown before an article began."""
    cal = pd.date_range(day - (HISTORY - 1) * DAY, day)
    with _db() as con:
        x = pd.read_sql_query("select article, day, n from views where day >= ?", con, params=(f"{cal[0]:%Y-%m-%d}",))
    x = (
        x.assign(day=pd.to_datetime(x["day"]).astype("datetime64[ns]"))
        .pivot(index="day", columns="article", values="n")
        .reindex(cal)
        .fillna(0.0)
    )
    out = {}
    for n, c in names.items():
        v = sum(x[a] if a in x else pd.Series(0.0, cal) for a in c["articles"])
        out[n] = v.where(v.index >= c["from"]) if c.get("from") else v
    V = pd.DataFrame(out, dtype=float)
    seen, total = (V.tail(28).sum() > 0).mean(), V.sum(axis=1)
    if not seen >= 0.9 or not total.iloc[-1] > 0.3 * total.tail(29).median():
        with _db() as con:  # ask again on the next try
            con.executemany(
                "update upto set day = ? where article = ?",
                [(f"{day - DAY:%Y-%m-%d}", a) for c in names.values() for a in c["articles"]],
            )
        raise RuntimeError(
            f"page views of {day.date()} look incomplete ({seen:.0%} of the articles had readers in four weeks)"
        )
    return V


def measures(v: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """The reviewer's three logs; the days compared with must hold some views."""
    s3, s28 = v.rolling(3).sum(), v.rolling(28).sum()
    b3 = sum(s3.shift(7 * k) for k in range(1, 9)) / 8
    b84 = v.rolling(84).sum().shift(28) / 3
    f = lambda a, b: np.log((a + 1) / (b + 1)).where(b > 0)
    return {"a3": f(s3, b3), "a28": f(s28, b84), "yoy28": f(s28, s28.shift(364))}


def rank(x: pd.DataFrame) -> pd.DataFrame:
    return x.rank(axis=1, pct=True)


# ── IDX ──
def idx_facts(L: Rows, session: pd.Timestamp) -> Rows:
    """Prices with dividends in, triggers and breadth up to `session`, and the articles needed since the voters last
    played."""
    p = idx_panel.load(session, IDX_DAYS)
    D = idx_signals(iv.frames(p, nn.exchange(p)))
    since = D["days"].get_indexer([pd.Timestamp(L["voters"]["day"])])[0]
    if since < 60:
        raise RuntimeError(f"the IDX voters stand at {L['voters']['day']}, which is not in the price panel")
    known = config()["articles"]["idx"]
    names = {n: known[n] for n in D["C"].columns[D["liquid"].iloc[since:].any()] if n in known}
    return D | {"since": since, "names": names, "articles": [a for c in names.values() for a in c["articles"]]}


def idx_signals(m: dict[str, pd.DataFrame]) -> Rows:
    traded, C = m["C"].notna(), m["C"].ffill()
    r = C.pct_change(fill_method=None)
    sd = r.rolling(60, min_periods=40).std().shift(1)
    high = {k: (C >= C.rolling(k).max() * 0.99999) & traded for k in (50, 250)}
    jump = (r > 2.5 * sd) & traded & (sd > 0)
    ma = {k: C.rolling(k).mean() for k in (20, 50)}
    liquid = (m["R"] * m["V"]).fillna(0).rolling(20).median() >= 2e9
    return {
        "days": C.index,
        "C": C,
        "liquid": liquid,
        "traded": traded,
        "O": m["O"],
        "H": m["H"],
        "L": m["L"],
        "F": m["C"] / m["R"],
        "ma20": ma[20],
        "ma50": ma[50],
        "bull": (C > ma[50]).where(liquid).mean(axis=1) > 0.5,
        "on": {"h250": high[250], "h50": high[50], "jump": jump, "h50|jump": high[50] | jump},
    }


def idx_ranks(D: Rows, V: pd.DataFrame, late: int) -> dict[str, pd.DataFrame]:
    """Attention ranks by session among the liquid stocks with an article; `late` days lie between a session and the
    views it reads."""
    M = {
        k: x.set_axis(x.index + late * DAY).reindex(index=D["days"], columns=D["C"].columns)
        for k, x in measures(V).items()
    }
    ok = D["liquid"] & M["a3"].notna() & M["a28"].notna() & M["yoy28"].notna()
    R = {k: rank(x.where(ok)) for k, x in M.items()}
    return R | {"mix": rank(sum(R.values()) / 3), "none": ok.astype(float).where(ok)}


def idx_wants(version: str, D: Rows, R: dict[str, pd.DataFrame], t: int) -> list[int]:
    """Column numbers to buy at the next opening, first choice first. A version without attention draws its order:
    `#seed` at its end."""
    version, _, draw = version.partition("#")
    on, by, least, bull, *_ = version.split()
    if bull == "b1" and not D["bull"].iloc[t]:
        return []
    x = R[by].iloc[t].to_numpy(dtype=float)
    x = np.where(D["on"][on].iloc[t].to_numpy() & (x > float(least)), x, 0.0).astype("f4")
    if draw:
        x = np.where(x > 0, np.random.default_rng([int(draw), D["days"][t].toordinal()]).random(len(x)), 0.0)
    return list(np.argsort(-x, kind="stable")[: int((x > 0).sum())])


def step(b: Rows, version: str, D: Rows, t: int, wants: list[int]) -> None:
    """Session t on one voter: sales, then purchases at the opening, then the close decides who leaves. `held`: column
    -> [shares, sessions, leaving]."""
    *_, leave, slots = version.partition("#")[0].split()
    O, C, before, F = (D[k][t] for k in ("o", "c", "p", "f"))
    held, sold, slots = b["held"], set(), int(slots[1:])
    for j in [j for j, h in held.items() if h[2] and D["ok"][t, j] and O[j] > 0]:
        price, ref = round(float(O[j] / F[j]), 2), before[j] / F[j]
        if D["one"][t, j] and price < ref * 0.94:
            continue  # stuck at the lower limit all day
        b["cash"] += held.pop(j)[0] * (price - _tick(price)) * F[j] * iv.SELL
        sold.add(j)
    for j in wants:
        if len(held) >= slots:
            break
        if j in held or j in sold or not D["ok"][t, j] or not O[j] > 0:
            continue
        price, ref = round(float(O[j] / F[j]), 2), float(before[j] / F[j])
        top = ref * (1 + (0.35 if ref <= 200 else 0.25 if ref <= 5000 else 0.20))
        if price >= top - _tick(top) - 1e-6:
            continue  # opened at the upper limit: nobody sells
        paid = (price + _tick(price)) * iv.BUY * 100
        lots = np.floor(min(b["worth"] / slots, b["cash"]) / paid)
        if lots >= 1:
            b["cash"] -= lots * paid
            held[j] = [lots * 100 / F[j], 0, False]
    worth = b["cash"]
    for j, h in held.items():
        worth += h[0] * C[j]
        h[1] += 1
        h[2] = bool(h[2] or (C[j] < D[leave][t, j] if leave.startswith("ma") else h[1] >= int(leave[1:])))
    b["ret"], b["worth"] = worth / b["worth"] - 1, worth


def _tick(price: float) -> float:
    return idx_tick(price, _bands())


@lru_cache(maxsize=1)
def _bands() -> list[Rows]:
    return sb._idx_cfg()["tick_size_bands"]


def arrays(D: Rows) -> Rows:
    """The frames `step` reads, as plain arrays."""
    a = lambda k: D[k].to_numpy(dtype=float)
    c = a("C")
    return D | {
        "o": a("O"),
        "c": c,
        "p": np.vstack([np.full(c.shape[1], np.nan), c[:-1]]),
        "f": a("F"),
        "ok": D["traded"].to_numpy(),
        "one": a("H") == a("L"),
        "ma20": a("ma20"),
        "ma50": a("ma50"),
    }


def pack(b: Rows, D: Rows, t: int) -> Rows:
    """For the file: holdings by name in rupiah at the close, so no price scale is kept."""
    return {
        "worth": round(b["worth"], 2),
        "cash": round(b["cash"], 2),
        "held": {D["C"].columns[j]: [round(h[0] * D["c"][t, j], 2), h[1], h[2]] for j, h in b["held"].items()},
    }


def unpack(b: Rows, D: Rows, t: int) -> Rows:
    at = {n: j for j, n in enumerate(D["C"].columns)}
    return {
        "worth": b["worth"],
        "cash": b["cash"],
        "held": {at[n]: [h[0] / D["c"][t, at[n]], h[1], h[2]] for n, h in b["held"].items()},
    }


def plan(b: Rows, version: str, D: Rows, t: int, wants: list[int]) -> dict[int, float]:
    """Shares of its equity after the next opening, if everybody fills at tonight's close."""
    size = 1 / int(version.partition("#")[0].split()[-1][1:])
    after = {j: h[0] * D["c"][t, j] / b["worth"] for j, h in b["held"].items() if not h[2]}
    cash = 1 - sum(after.values())
    for j in wants:
        if len(after) >= round(1 / size) or cash < size / 4:
            break
        if j not in b["held"]:
            after[j] = min(size, cash)
            cash -= after[j]
    return after


def idx_decide(L: Rows, D: Rows, session: pd.Timestamp, day: pd.Timestamp) -> list[Rows]:
    """Play the voters up to `session`, book their returns, and order what separates the account from their mean."""
    D = arrays(D)
    R = idx_ranks(D, counts(D["names"], day), (session - day).days)
    now, keys, books = D["since"], versions("idx", session), {}
    for k in keys:
        if k not in L["voters"]["books"]:
            raise RuntimeError(f"the IDX version {k} has no start state: run wire_watched_winners.py")
        books[k] = unpack(L["voters"]["books"][k], D, now)
    for t in range(now + 1, len(D["days"])):
        for k, b in books.items():
            step(b, k, D, t, idx_wants(k, D, R, t - 1))
        book_returns(L, "idx", D["days"][t], {k: b["ret"] for k, b in books.items()})
    last = len(D["days"]) - 1
    L["voters"] = {"day": f"{session:%Y-%m-%d}", "books": {k: pack(b, D, last) for k, b in books.items()}}
    plans = {k: plan(b, k, D, last, idx_wants(k, D, R, last)) for k, b in books.items()}
    want = {
        book: mean(
            [
                {D["C"].columns[j]: w for j, w in plans[k].items()}
                for k in five(book, "idx", session + pd.offsets.BDay())
            ]
        )
        for book in ("watched", "plain")
    }
    L["plain"]["idx"] = want["plain"]
    return orders(want["watched"], L["units"]["idx"], BAND)


# ── US ──
def us_facts(L: Rows, session: pd.Timestamp) -> Rows | None:
    """The winners of every momentum rule in use since the last selection, and their articles; None while the bars
    come in."""
    known = config()["articles"]["us"]
    bars = us_panel(session, sorted(known))
    if bars is None:
        return None
    D = us_signals(bars, known)
    since = D["days"].get_indexer([pd.Timestamp(L["chosen"]["day"])])[0]
    if since < 252:
        raise RuntimeError(f"the US selections stand at {L['chosen']['day']}, which is not in the price panel")
    watched = {" ".join(v.split()[:2]) for y in running(session) for v in config()["picks"][y]["watched"]["us"]}
    D["win"] = {k: us_winners(D, k, since) for k in {" ".join(v.split()[:2]) for v in versions("us", session)}}
    won = np.any([D["win"][k].to_numpy().any(axis=0) for k in watched], axis=0)
    names = {n: known[n] for n in D["listed"].columns[won]}
    return D | {"since": since, "names": names, "articles": [a for c in names.values() for a in c["articles"]]}


def us_panel(session: pd.Timestamp, names: list[str]) -> dict[str, pd.DataFrame] | None:
    """Daily bars of the whole list up to `session`, kept on disk: a day adds the last sessions, a moved history is
    read again in full.
    PART names a call; None until the last ones are in."""
    path, start = CACHE / "us_bars.parquet", session - (US_DAYS + 100) * DAY
    old = pd.read_parquet(path) if path.exists() else pd.DataFrame(columns=["day", "sym", *idx_panel.FIELDS])
    if not len(old) or old["day"].max() < session:
        since = min(old["day"].max(), session) - 12 * DAY if len(old) else start
        part = _work.get("us bars", {})
        if part.get("session") != session:
            got = idx_panel._fetch(["SPY"], since, session)
            if (
                "SPY" not in got or got["SPY"].index[-1] != session
            ):  # asked first: on a holiday the other 1,400 stay unasked
                raise RuntimeError(f"no {session.date()} session at Yahoo yet (or a holiday)")
            part = _work["us bars"] = {"session": session, "got": got, "left": names}
        ask = part["left"][:PART]
        part["got"] |= idx_panel._fetch(
            ask, since, session, must=set(old.loc[old["day"] >= since, "sym"]) & set(ask) if len(old) else None
        )
        part["left"] = part["left"][PART:]
        if part["left"]:
            return None
        got = _work.pop("us bars")["got"]
        past = {s: g.set_index("day")["close"] for s, g in old.groupby("sym", observed=True)}
        again = [s for s, f in got.items() if idx_panel._moved(past.get(s), f)] if len(old) else []
        for s in again:  # on two price scales until its history is here
            got.pop(s)
        got |= idx_panel._fetch(again, start, session, must=set(again)) if again else {}
        keep = old[(old["day"] >= start) & ~old["sym"].isin(again)]
        fresh = idx_panel._long(got)
        old = pd.concat([keep, fresh], ignore_index=True) if len(keep) else fresh
        old = old.drop_duplicates(["sym", "day"], keep="last").sort_values(["sym", "day"], ignore_index=True)
    x = {k: old.pivot(index="day", columns="sym", values=k) for k in idx_panel.FIELDS}
    days = x["close"].index[x["close"]["SPY"].notna() & (x["close"].index <= session)]
    x = {k: f.reindex(days).drop(columns="SPY").rename_axis(index=None, columns=None) for k, f in x.items()}
    lately = x["close"].iloc[-6:-1].notna().any()
    if not (cover := x["close"].iloc[-1][lately].notna().mean()) >= US_COVER:
        raise RuntimeError(f"only {cover:.0%} of the US list has a {session.date()} bar")
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    old.to_parquet(tmp, index=False)
    os.replace(tmp, path)
    return x


def us_signals(x: dict[str, pd.DataFrame], known: dict[str, Rows]) -> Rows:
    """Momentum and the list of the day. A day without a bar counts as no move, as in the test."""
    close, div = x["close"], x["div"].fillna(0)
    R = (close.ffill() / close.ffill().shift(1) - 1 + div / close.ffill().shift(1)).where(close.notna()).fillna(0)
    gap = (x["open"] / close).where(lambda f: (f > 0.2) & (f < 5)).fillna(1.0)
    px = (1 + R).cumprod()
    lp, vol = np.log(px), R.rolling(126).std()
    shares = pd.Series({n: known[n]["shares"] for n in close.columns})
    later = x["split"].where(lambda f: f > 0).fillna(1.0)
    shares = (
        shares * later[later.index > pd.Timestamp(config()["made"])].prod()
    )  # Yahoo restates old prices for a split, not this list
    recent = close.ffill(limit=5)
    began = pd.Series(
        {
            n: pd.Timestamp(known[n]["from"]) + 391 * DAY if known[n].get("from") else pd.Timestamp(0)
            for n in close.columns
        }
    )
    old_enough = pd.DataFrame(close.index.to_numpy()[:, None] > began.to_numpy()[None], close.index, close.columns)
    listed = (
        (recent * shares > 1e9)
        & (recent > 5)
        & ((close * x["volume"]).rolling(20, min_periods=5).mean() > 5e6)
        & old_enough
    )
    mom = {"r126": lp - lp.shift(126), "r252_21": lp.shift(21) - lp.shift(252), "hi52": lp - lp.rolling(252).max()}
    return {
        "days": close.index,
        "listed": listed,
        "open": px * gap,
        "last": close.apply(pd.Series.last_valid_index),
        "close": close,
        "mom": mom | {"rv": (mom["r126"] / vol).replace([np.inf, -np.inf], np.nan)},
    }


def us_winners(D: Rows, rule: str, since: int) -> pd.DataFrame:
    """The best part of the day's list by one momentum rule, from session `since` on."""
    name, width = rule.split()
    return rank(D["mom"][name].astype("f4").where(D["listed"]).iloc[since:]).astype("f4") > 1 - float(width)


def us_select(version: str, win: pd.DataFrame, M: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Which winners a version buys, session x stock."""
    _, _, by, part, _ = version.split()
    if by == "none":
        return win
    Q = {
        k: rank(x.reindex(index=win.index, columns=win.columns).astype("f4").where(win)).astype("f4")
        for k, x in M.items()
        if by in (k, "mix")
    }
    score = (
        sum(Q.values()) / 3 if by == "mix" else Q[by]
    )  # single precision, as the reviewer: ties are common and rounding settles them
    return rank(score).astype("f4") > 1 - 1 / int(part.split("/")[1])


def tranche(rows: list[str], hold: int) -> dict[str, float]:
    """Equal money in each of the last `hold` selections, equal inside each."""
    out: dict[str, float] = {}
    for row in rows[-hold:]:
        names = row.split()
        for n in names:
            out[n] = out.get(n, 0.0) + 1 / len(names) / hold
    return out


def us_return(rows: list[str], hold: int, opens: pd.DataFrame, u: int) -> float:
    """What a version made from the opening of session u to the next one. `rows` ends with the selection made at the
    close before u."""
    held, before = pd.Series(tranche(rows, hold), dtype=float), pd.Series(tranche(rows[:-1], hold), dtype=float)
    r = lambda t, names: (opens.iloc[t + 1] / opens.iloc[t] - 1).reindex(names).fillna(0)
    drift = before * (1 + r(u - 1, before.index)) / (1 + (before * r(u - 1, before.index)).sum())
    return float((held * r(u, held.index)).sum() - sb.VENUE["us"]["buy"] * held.sub(drift, fill_value=0).abs().sum())


def us_decide(L: Rows, D: Rows, session: pd.Timestamp, day: pd.Timestamp) -> list[Rows]:
    """Add the selections since the last look, book the finished day, and order every name to its new weight, as in
    the test."""
    M = {k: x.set_axis(x.index + (session - day).days * DAY) for k, x in measures(counts(D["names"], day)).items()}
    keys, rows, n = versions("us", session), copy.deepcopy(L["chosen"]["rows"]), D["since"]
    picks = {k: us_select(k, D["win"][" ".join(k.split()[:2])], M) for k in keys}
    hold = {k: int(k.split()[-1][1:]) for k in keys}
    for t in range(n + 1, len(D["days"])):
        book_returns(L, "us", D["days"][t - 1], {k: us_return(rows[k][:-1], hold[k], D["open"], t - 1) for k in keys})
        for k in keys:
            row = picks[k].loc[D["days"][t]]
            rows[k] = [*rows[k], " ".join(row.index[row])][-(hold[k] + 3) :]
    L["chosen"] = {"day": f"{session:%Y-%m-%d}", "rows": {k: rows[k] for k in keys}}
    want = {
        book: mean([tranche(rows[k], hold[k]) for k in five(book, "us", session + pd.offsets.BDay())])
        for book in ("watched", "plain")
    }
    unit, trades = L["units"]["us"], (D["last"] >= D["days"][-GONE])[lambda x: x].index
    for s in [s for s in unit["positions"] if s in D["last"] and s not in trades]:
        sb._sell(
            BOOKS["us"],
            unit,
            s,
            unit["positions"][s]["qty"],
            unit["positions"][s]["price"],
            f"{session:%Y-%m-%d}",
            "no longer traded",
        )
    unit["trades"] = unit["trades"][-200:]
    want = {  # a pick that was taken over since cannot be bought: its share stays cash, as in the test
        book: {s: v for s, v in w.items() if s in trades or s in unit["positions"]} for book, w in want.items()
    }
    L["plain"]["us"] = want["plain"]
    return orders(want["watched"], unit, 0.0)


# ── coins ──
def coin_facts(L: Rows, now: float) -> Rows:
    """Closed daily bars of every coin with an article that trades now."""
    today, known, live = (
        pd.Timestamp(now, unit="s", tz="UTC").floor("D"),
        config()["articles"]["coin"],
        set(Binance().perps()),
    )
    held = {s for s in L["units"]["coin"]["positions"] if s in live}
    syms = [s for s in known if s in live]
    if len(syms) < 40 or "BTCUSDT" not in syms:
        raise RuntimeError(f"Binance lists only {len(syms)} of the coins with an article")
    close, qv, _ = fb.bars(syms, today, COIN_DAYS)
    if lost := held - set(close.columns[close.iloc[-1].notna()]):
        raise RuntimeError(f"no bar of yesterday for {', '.join(sorted(lost))}")
    close, qv = close.tz_localize(None), qv.tz_localize(None)
    names = {s: known[s] for s in close.columns}
    return {
        "close": close,
        "qv": qv,
        "names": names,
        "articles": list(dict.fromkeys(a for c in names.values() for a in c["articles"])),
    }


def coin_weights(
    close: pd.DataFrame, qv: pd.DataFrame, M: dict[str, pd.DataFrame], keys: list[str]
) -> dict[str, pd.DataFrame]:
    """Weights of each version by day x coin: row d is decided at the end of day d and held on day d + 1. M: measures
    on the days they are read."""
    M = {k: x.reindex(index=close.index, columns=close.columns) for k, x in M.items()}
    listed = (
        (qv.rolling(30, min_periods=15).median() >= 2e6)
        & (close.notna().cumsum() >= 30)
        & close.notna()
        & M["a3"].notna()
    )
    R = {k: rank(x.where(listed)) for k, x in M.items()}
    R["mix"] = rank((sum(x.fillna(0.5) for x in R.values()) / 3).where(listed))
    r = close.pct_change(fill_method=None)
    on = {
        "h20": close >= close.rolling(20).max(),
        "h50": close >= close.rolling(50).max(),
        "jump": r > 2.5 * r.rolling(60, min_periods=30).std().shift(1),
    }
    btc, out = close["BTCUSDT"], {}
    up = btc > btc.rolling(100).mean()
    for k in keys:
        when, by, least, hold, bull, cap = k.split()
        s = on[when] & listed if by == "none" else on[when] & listed & (R[by] > float(least))
        a = (s.astype(float).rolling(int(hold[1:]), min_periods=1).max() > 0) & close.notna()
        a = a.mul(up, axis=0) if bull == "b1" else a
        out[k] = a.astype(float).mul((1 / a.sum(axis=1).clip(lower=1)).clip(upper=float(cap[1:])), axis=0)
    return out


def coin_returns(W: pd.DataFrame, ret: pd.DataFrame, paid: pd.DataFrame) -> pd.Series:
    """The tested account: yesterday's row held today, costs on what changed after the drift, funding on top."""
    side = pd.Series({s: fb.side_cost(s) for s in W.columns})
    held, r = W.shift(1).fillna(0), ret.fillna(0) - paid.reindex(index=ret.index, columns=ret.columns).fillna(0)
    gross = (held * r).sum(axis=1)
    drift = (held * (1 + r)).div(1 + gross, axis=0).shift(1).fillna(0)
    return gross - ((held - drift).abs() * side).sum(axis=1)


def coin_job(L: Rows, D: Rows, day: pd.Timestamp, now: float) -> None:
    """One rebalance at the prices of this moment, and the finished days in the tested arithmetic."""
    unit, close, today = L["units"]["coin"], D["close"], pd.Timestamp(now, unit="s").floor("D")
    M = {k: x.set_axis(x.index + (today - DAY - day)) for k, x in measures(counts(D["names"], day)).items()}
    A = coin_weights(close, D["qv"], M, versions("coin", today))
    todo = [d for d in close.index[-10:] if d > last_day(L, "coin")]
    busy = {s for a in A.values() for s in a.columns[(a.tail(len(todo) + 1) > 0).any()]} if todo else set()
    since = min(unit["last"] or now, todo[0].timestamp() + 60 if todo else now)
    stamps = fb.paid(sorted(busy | set(unit["positions"])), since, now)
    paid = pd.DataFrame(0.0, close.index, close.columns)
    for s in busy:
        for r in stamps.get(
            s, []
        ):  # a stamp carries a few milliseconds; the one of 00:00 belongs to the day that just ended
            d = (pd.Timestamp(r["fundingTime"], unit="ms").round("min") - pd.Timedelta(minutes=1)).floor("D")
            if d in paid.index:
                paid.loc[d, s] += float(r["fundingRate"])
    made = {k: coin_returns(a, close.pct_change(fill_method=None), paid) for k, a in A.items()}
    for d in todo:
        book_returns(L, "coin", d, {k: float(x[d]) for k, x in made.items()})
    want = {book: mean([A[k].iloc[-1].to_dict() for k in five(book, "coin", today)]) for book in ("watched", "plain")}
    L["plain"]["coin"] = want["plain"]
    px = fb.prices()
    if lost := [s for s in want["watched"] if s not in px]:
        raise RuntimeError(f"no price for {', '.join(lost)}")
    if L["since"] is None:
        split_again(L, now)  # before the first trade, so that its cost counts
    fb.rebalance(unit, pd.Series(want["watched"], dtype=float), px, stamps, now, halt=100.0)
    unit["error"], unit["next_try"], unit["days"] = None, 0.0, unit["days"][-90:]
    close_day(L, now, px)


# ── the two books of the test: with attention and without ──
def five(book: str, market: str, day: pd.Timestamp) -> list[str]:
    return config()["picks"][pick_year(day.year)][book][market]


def mean(books: list[dict[str, float]]) -> dict[str, float]:
    out: dict[str, float] = {}
    for b in books:
        for n, w in b.items():
            out[n] = out.get(n, 0.0) + w / len(books)
    return {n: round(w, 7) for n, w in out.items() if w > 1e-7}


def orders(want: dict[str, float], unit: Rows, band: float) -> list[Rows]:
    """Sell what nobody wants any more, then bring the rest to its weight, the widest gap first."""
    held = {s: p.get("weight", 0.0) for s, p in unit["positions"].items()}
    out = [{"sym": s, "sell": 1.0, "at": "open", "why": "left the list"} for s in held if s not in want]
    gaps = sorted(((w - held.get(s, 0.0), s) for s, w in want.items()), key=lambda g: -abs(g[0]))
    return out + [
        {"sym": s, "to": round(want[s], 6), "at": "open", "why": "winner people look up"}
        for g, s in gaps
        if abs(g) > band
    ]


def book_returns(L: Rows, market: str, day: pd.Timestamp, made: dict[str, float]) -> None:
    """One finished day of every book and choice still in use, as the mean of its five versions."""
    for y in running(day):
        for book in ("watched", "plain"):
            keys = config()["picks"][y][book][market]
            L["model"].setdefault(f"{book} {y} {market}", {})[f"{day:%Y-%m-%d}"] = round(
                sum(made[k] for k in keys) / len(keys), 8
            )


def last_day(L: Rows, market: str) -> pd.Timestamp:
    return pd.Timestamp(max(d for k, days in L["model"].items() if k.endswith(f" {market}") for d in days))


def series(L: Rows, book: str, year: str, market: str) -> pd.Series:
    """Daily returns of that January's five, also from before it. Coins trade seven days: their weekend goes to
    Monday."""
    x = pd.Series(L["model"].get(f"{book} {year} {market}", {}), dtype=float)
    x.index = pd.DatetimeIndex(x.index)
    x = x.sort_index()
    if market == "coin" and len(x):
        to = x.index + pd.to_timedelta(
            np.where(x.index.day_of_week == 5, 2, np.where(x.index.day_of_week == 6, 1, 0)), unit="D"
        )
        x = np.expm1(np.log1p(x.clip(lower=-0.99)).groupby(to).sum())
    return x


def split(L: Rows, book: str, first: pd.Timestamp) -> dict[str, float]:
    """Money a market from `first` on: the inverse of the volatility of this year's five on the 126 days before."""
    inv = {}
    for m in MARKETS:
        x = series(L, book, pick_year(first.year), m)
        x = x[x.index < first].tail(LOOK)
        if len(x) >= LEAST and x.std() > 0:
            inv[m] = 1 / x.std()
    if not inv:
        raise RuntimeError("no past returns to split the money by")
    return {m: float(inv.get(m, 0.0) / sum(inv.values())) for m in MARKETS}


def joined(L: Rows, book: str, start: pd.Timestamp) -> pd.Series:
    """The reviewer's join from `start` on: split again on the first day of each month, 0.1% on the money moved."""
    X = pd.DataFrame(
        {
            m: pd.concat(
                [
                    x[x.index.year == y]
                    for y in range(start.year, datetime.now(UTC).year + 2)
                    if len(x := series(L, book, pick_year(y), m))
                ]
            )
            for m in MARKETS
        }
    )
    X, out, before = X[X.index >= start], [], pd.Series(0.0, list(MARKETS))
    for _, g in X.groupby(X.index.to_period("M")):
        w = pd.Series(split(L, book, g.index[0]))
        e = (1 + g.fillna(0)).cumprod() * w
        total = e.sum(axis=1) + 1 - w.sum()
        r = total / total.shift(1).fillna(1) - 1
        r.iloc[0] -= FEE * (w - before).abs().sum()
        out.append(r)
        before = e.iloc[-1] / total.iloc[-1]
    return pd.concat(out) if out else pd.Series(dtype=float)


# ── the account ──
def equity0(market: str) -> float:
    return EQUITY0 if market == "coin" else BOOKS[market].equity0


def unit_worth(L: Rows, market: str) -> float:
    return float(L["units"][market]["equity"] or equity0(market))


def shares_now(L: Rows) -> dict[str, float]:
    """What each part is worth today as a share of the money the account was split on."""
    return {m: s * unit_worth(L, m) / L["base"][m] for m, s in L["share"].items()}


def worth(L: Rows) -> float:
    return L["start"] * (sum(shares_now(L).values()) + 1 - sum(L["share"].values()))


def split_again(L: Rows, now: float) -> None:
    day = pd.Timestamp(now, unit="s").floor("D")
    value = worth(L)
    old = {m: L["start"] * s / value for m, s in shares_now(L).items()}
    new = split(L, "watched", day)
    L["start"] = value * (1 - FEE * sum(abs(new[m] - old.get(m, 0.0)) for m in MARKETS))
    L["share"], L["base"], L["month"] = (
        {m: round(w, 6) for m, w in new.items()},
        {m: unit_worth(L, m) for m in MARKETS},
        f"{day:%Y-%m}",
    )
    L["since"] = L["since"] or now


def close_day(L: Rows, now: float, px: dict[str, float]) -> None:
    """Once a UTC day, after the coins traded: the account's line, the money split on a new month, and the stop."""
    day, before = pd.Timestamp(now, unit="s").floor("D"), L["equity"]
    if L["month"] != f"{day:%Y-%m}":
        split_again(L, now)
    L["equity"] = worth(L)
    L["peak"] = max(L["peak"], L["equity"])
    start = pd.Timestamp(L["since"], unit="s").floor("D")
    total = lambda book: round(100 * float((1 + joined(L, book, start)).prod() - 1), 3)
    L["days"].append(
        {
            "day": f"{day:%Y-%m-%d}",
            "t": now,
            "equity": round(L["equity"], 2),
            "ret_pct": round(100 * (L["equity"] / before - 1), 4),
            "share": {m: round(s * L["start"] / L["equity"], 4) for m, s in shares_now(L).items()},
            "names": {m: len(L["units"][m]["positions"]) for m in MARKETS},
            "model_pct": total("watched"),
            "plain_pct": total("plain"),
            "plain_names": {m: len(L["plain"].get(m, {})) for m in MARKETS},
        }
    )
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        fb.trade_to(L["units"]["coin"], pd.Series(dtype=float), px)
        for m in ("idx", "us"):
            L["units"][m]["killed"] = f"{day:%Y-%m-%d}"  # the stock account sells everything at its next opening


BOOKS = {  # the stop is the account's, never a part's
    "idx": sb.Book(RULE, FILE, "idx", lambda *_: [], 100.0, TIER, TESTED, 5 * VOTER_CASH),
    "us": sb.Book(RULE, FILE, "us", lambda *_: [], 100.0, TIER, TESTED, 1_000_000.0),
}
FACTS: dict[str, Callable[[Rows, pd.Timestamp], Rows | None]] = {"idx": idx_facts, "us": us_facts}
DECIDE: dict[str, Callable[[Rows, Rows, pd.Timestamp, pd.Timestamp], list[Rows]]] = {"idx": idx_decide, "us": us_decide}


def blank() -> Rows:
    """A new account, with the versions as they stood on the seed day."""
    seed = json.loads((CONFIG / "watched_winners_seed.json").read_text(encoding="utf-8"))
    return {
        "since": None,
        "equity": EQUITY0,
        "peak": EQUITY0,
        "start": EQUITY0,
        "month": None,
        "share": {},
        "base": {},
        "killed": None,
        "days": [],
        "units": {m: copy.deepcopy(fb.BLANK if m == "coin" else sb.BLANK) for m in MARKETS},
        "plain": {},
        **seed,
    }


# ── the clock ──
def due(L: Rows, market: str, now: float) -> bool:
    unit = L["units"][market]
    if now < unit["next_try"] or (L["killed"] and not unit["positions"]):
        return False
    if market == "coin":
        return not L["killed"] and fb.due(unit, now)
    return unit["checked"] != sb.session_due(BOOKS[market], now).date().isoformat()


def prepared(
    market: str, key: Any, facts: Callable[[], Rows | None], last: pd.Timestamp
) -> tuple[Rows, pd.Timestamp] | None:
    """The facts and the day of views to use, once every article is read; None while the reading goes on."""
    if _work.get(market, {}).get("key") != key:
        if (found := facts()) is None:
            return None
        _work[market] = {"key": key, "facts": found, "left": None}
    work, day = _work[market], newest()
    if day is None:
        return None
    day = min(day, last)
    if day < last - STALE * DAY:
        raise RuntimeError(f"the newest page views are of {day.date()}")
    if left := read(work["facts"]["articles"], day):
        if left != work["left"]:
            work |= {"left": left, "moved": time.time()}
        if time.time() - work["moved"] > PATIENCE:
            raise RuntimeError(f"{left} articles to read and none came in for an hour")
        return None
    return work["facts"], day


def look(L: Rows, market: str, now: float) -> bool:
    """One market's work of the day on `L`; False while its page views are still being read."""
    if market == "coin":
        today = pd.Timestamp(now, unit="s").floor("D")
        if got := prepared(market, today, lambda: coin_facts(L, now), today - 2 * DAY):
            coin_job(L, *got, now)
        return bool(got)
    b = BOOKS[market]
    session = sb.session_due(b, now)
    if L["killed"] or now >= sb.next_open(b, session):  # too late for orders: only the bars are played
        sb.advance(b, L["units"][market], now)
        return True
    got = prepared(market, session, lambda: FACTS[market](L, session), session - DAY)
    if got:
        sb.advance(replace(b, decide=lambda s, _: DECIDE[market](L, got[0], s, got[1])), L["units"][market], now)
    return bool(got)


def tick(now: float | None = None) -> None:
    """One guarded look. The slow part runs without the lock; the ledger is only written if nobody else moved it."""
    now = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = bot._read(FILE, {}) or blank()
    todo = [m for m in ("coin", "idx", "us") if due(old, m, now)]
    if not todo or bot.lid_closed():
        return
    for m in todo:
        new = copy.deepcopy(old)
        try:
            if not look(new, m, now):
                continue
            new["units"][m]["error"], new["units"][m]["next_try"] = None, 0.0
            _work.pop(m, None)
        except Exception as e:  # shown on the ledger and tried again; the account stays as it was
            log.exception("%s: the %s part failed", FILE, m)
            new = copy.deepcopy(old)
            new["units"][m] |= {
                "error": f"{type(e).__name__}: {str(e)[:150]}",
                "next_try": now + (fb.RETRY if m == "coin" else sb.RETRY),
            }
        with bot._lock() as got:
            if not got or (bot._read(FILE, {}) or old) != old:
                return
            bot._write(FILE, new)
        old = new


def status() -> Rows:
    """For the API. Reads the ledger only: no network."""
    L = blank() | bot._read(FILE, {})
    now, value = (shares_now(L), worth(L)) if L["share"] else ({}, EQUITY0)
    eq = np.array([EQUITY0] + [d["equity"] for d in L["days"]])
    errors = {m: u["error"] for m, u in L["units"].items() if u["error"]}
    held = [
        {
            "symbol": f"BINANCE:{s}.P" if m == "coin" else s,
            "side": "long",
            "market": m,
            **p,
            "weight": round(p.get("weight", 0.0) * now.get(m, 0.0) * L["start"] / value, 5),
        }
        for m, u in L["units"].items()
        for s, p in u["positions"].items()
    ]
    last = L["days"][-1] if L["days"] else {}
    return {
        "rule": RULE,
        "tier": TIER,
        "venue": VENUE,
        "currency": "USD",
        "since": L["since"],
        "state": "killed" if L["killed"] else "running" if L["since"] else "waiting",
        "error": L.get("error") or "; ".join(f"{m}: {e}" for m, e in errors.items()) or None,
        "late": sum(L["units"][m]["late"] for m in ("idx", "us")),
        "equity": round(value, 2),
        "equity0": EQUITY0,
        "return_pct": round(100 * (value / EQUITY0 - 1), 3),
        "halt_pct": HALT,
        "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3),
        "closed": None,
        "win_pct": None,
        "tested": TESTED,
        "positions": sorted(held, key=lambda p: -p["weight"]),
        "orders": [o | {"market": m} for m in ("idx", "us") for o in L["units"][m]["orders"]],
        "made": max((L["units"][m]["made"] or 0 for m in ("idx", "us")), default=0) or None,
        "trades": [t | {"market": m} for m in ("idx", "us") for t in L["units"][m]["trades"][-25:]],
        "days": L["days"][-90:],
        "parts": {
            m: {
                "share": round(now.get(m, 0.0) * L["start"] / value, 4),
                "equity": round(unit_worth(L, m), 2),
                "return_pct": round(100 * (unit_worth(L, m) / equity0(m) - 1), 3),
                "currency": "IDR" if m == "idx" else "USD",
                "names": len(L["units"][m]["positions"]),
            }
            for m in MARKETS
        },
        "plain": {
            "what": "the same book without the attention step",
            "return_pct": last.get("plain_pct"),
            "with_attention_pct": last.get("model_pct"),
            "holds": {m: dict(sorted(w.items(), key=lambda kv: -kv[1])[:40]) for m, w in L["plain"].items()},
        },
    }
