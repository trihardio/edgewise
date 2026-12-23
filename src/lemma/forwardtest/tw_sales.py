"""Taiwan monthly sales on paper (round 20, lab asia_stocks): own the companies whose sales just surprised upward. Two accounts.

Every listed Taiwanese company publishes last month's sales by the 10th. The rule is the reviewer's rebuild,
`scripts/research/round20/review_asia_stocks/core.py`, copied and not changed (tests/test_tw_sales.py checks names and weights):
- Signal: the close of the first session on or after the 11th. Only stocks that traded TWD 10m that day, with two years of sales.
- Score `mix`: the mean rank of sales growth against its own last year, sales against their two-year high, growth against the last
  three months, growth itself, earnings yield (main board only) and the six-month price change with dividends put back.
- Orders: the next session's open. A held stock stays while it ranks in the first `keep` x `names`; the free places go to the best
  ranked, and all are made equal again. A stock that opens limit-up is not bought and its place stays in cash. One that opens
  limit-down or is halted cannot be sold and is held until the next month: halted is not gone.
- Insurers and groups that own one may publish until the 15th since January 2026, so they are left out.
- Costs as reviewed: 0.10% a side, 0.30% sales tax, one tick a side, 21% of every dividend, and at least TWD 80 commission an order.
The version of each year (score, names, keep) is the best Sharpe of 27 on the years before, in config/round20/tw_sales.json, made by
`scripts/research/round20/wire_tw_sales.py`.

A new account waits in cash for the next 11th, as the test never bought in the middle of a month. TWD 3m each: the reviewer lost nothing
to the minimum fee at that size (20 names: 25.3% a year, 19.1% on TWD 300,000), and an order stays near 3% of the day's trade in the
thinnest stock allowed. The two are one bet: with real money they get one shared budget.

Data, no key: the daily files and price-reset lists of TWSE and TPEx, and their open-data file of monthly sales, which holds one month,
so the 25 months before are kept in config/round20/tw_sales.npz and data/cache/tw_sales. The lab read the same figures on MOPS, whose
robots.txt keeps scripts out.
`stock_book` has no minimum fee, no Taiwanese price limits and no place left in cash, so the trades are here; its marks and screen are used.
"""

from __future__ import annotations

import copy
import io
import json
import logging
import math
import re
import threading
import time
from dataclasses import replace
from datetime import date, datetime, timedelta
from datetime import time as clock
from functools import lru_cache
from typing import Any
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import httpx
import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import stock_book as sb

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round20"
CACHE = bot.ROOT / "data/cache/tw_sales"
TAIPEI = ZoneInfo("Asia/Taipei")
FEE, TAX, DIV_TAX = 0.001, 0.003, 0.21    # a side (0.08% commission, 0.02% execution); on sales; on every dividend
COMMISSION, FLOOR = 0.0008, 80.0          # the commission is at least TWD 80 an order
LIMIT = 0.10                              # daily price limit
MIN_VALUE = 1e7                           # TWD traded on the signal day
FULL = 0.97                               # share of last month's companies that must have published before anything is ranked
GONE, LEFT = 240, 0.70                    # days without a line on either board before a stock is written off at 70%, as tested;
#                                           of 383 absences since 2004 that ended, 375 were shorter
JOIN = 7                                  # days after a signal in which a new account still joins that month
PAUSE = 2.5                               # seconds between two requests to one site
SEASON = 11                               # the first session on or after this day gives the signal
CODE = r"[1-9]\d{3}"
TWSE, TPEX = "https://www.twse.com.tw/rwd/zh/", "https://www.tpex.org.tw/www/zh-tw/"
SALES = "https://mopsfin.twse.com.tw/opendata/t187ap05_{}.csv"
RESETS = {"div": ("exRight/TWT49U", "bulletin/exDailyQ"), "cut": ("reducation/TWTAUU", "bulletin/revivt"),
          "par": ("change/TWTB8U", "bulletin/pvChgRslt")}
LEAST = {"main": (950, 0.90), "tpex": (750, 0.85)}  # rows of a day's file, and the share with a close: 1,000 and 811, 0.99 and 0.96 since 2024
SUFFIX = {"main": ".TW", "tpex": ".TWO"}
SALES_FACTS = ["sue", "rec", "acc1", "yoy"]
FACTS = {"sue": ["sue"], "four": SALES_FACTS, "mix": [*SALES_FACTS, "ep", "mom6"]}

sb.VENUE.setdefault("tw", {"tz": TAIPEI, "open": clock(9), "close": clock(13, 30), "index": "^TWII", "lot": 1, "buy": FEE,
                           "sell": FEE + TAX, "div_tax": DIV_TAX})


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads((CONFIG / "tw_sales.json").read_text(encoding="utf-8"))


def choice(board: str, year: int) -> tuple[str, int, int]:
    """(score, names, keep) of the January choice that rules this year; after the last one made, that one stays."""
    picks = config()["picks"][board]
    kind, names, keep = picks[max((y for y in picks if int(y) <= year), default=min(picks))]
    return kind, int(names), int(keep)


# ── the exchanges ──
_one, _last = threading.Lock(), {}


def _get(url: str) -> httpx.Response:
    host = urlparse(url).netloc
    with _one:
        time.sleep(max(0.0, PAUSE - (time.monotonic() - _last.get(host, -PAUSE))))
        try:
            r = httpx.get(url, headers={"User-Agent": "paper-research-reader"}, timeout=40)
        finally:
            _last[host] = time.monotonic()
    r.raise_for_status()
    return r


def _num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(r"[,\s]", "", regex=True), errors="coerce").astype("float64")


def roc(s: str) -> pd.Timestamp:
    """Taiwan counts years from 1911: 115/12/01, 115年12月01日 and 1151201 are 1 December 2026."""
    y, m, d = re.match(r"(\d{3})\D?(\d\d)\D?(\d\d)", s.strip()).groups()
    return pd.Timestamp(int(y) + 1911, int(m), int(d))


def sessions(first: pd.Timestamp, last: pd.Timestamp) -> pd.DatetimeIndex:
    """Every trading day of the months from `first` to `last`, as TWSE lists them."""
    days: list[pd.Timestamp] = []
    for month in pd.period_range(first, last, freq="M"):
        j = _get(f"{TWSE}afterTrading/FMTQIK?date={month.start_time:%Y%m%d}&response=json").json()
        if j.get("stat") != "OK":
            if month.start_time.year == last.year and month.start_time.month == last.month and "沒有符合" in str(j.get("stat")):
                continue  # the first days of a month, before its first session is listed
            raise RuntimeError(f"TWSE gives no trading days for {month}: {str(j.get('stat'))[:60]}")
        days += [roc(r[0]) for r in j["data"]]
    return pd.DatetimeIndex(sorted(days))


def twse_quotes(j: dict[str, Any]) -> pd.DataFrame:
    t = next((t for t in j.get("tables", []) if {"證券代號", "收盤價"} <= set(t.get("fields") or [])), None)
    if t is None:
        return pd.DataFrame()
    x = pd.DataFrame(t["data"], columns=t["fields"]).set_index("證券代號")
    sign = x["漲跌(+/-)"].str.replace(r"<[^>]+>", "", regex=True).str.strip()
    moved = _num(x["漲跌價差"]).abs() * sign.map({"+": 1.0, "-": -1.0})  # "X": a day without comparison, after a dividend or a split
    close = _num(x["收盤價"])
    return pd.DataFrame({"name": x["證券名稱"].str.strip(), "open": _num(x["開盤價"]), "high": _num(x["最高價"]), "low": _num(x["最低價"]),
                         "close": close, "value": _num(x["成交金額"]), "volume": _num(x["成交股數"]), "pe": _num(x["本益比"]),
                         "ref": close - moved.where(sign != "", 0.0)})


def tpex_quotes(j: dict[str, Any]) -> pd.DataFrame:
    t = (j.get("tables") or [{}])[0]
    if not t.get("data"):
        return pd.DataFrame()
    fields = [re.sub(r"\s|\(.*", "", f) for f in t["fields"]]
    x = pd.DataFrame(t["data"]).iloc[:, :len(fields)].set_axis(fields, axis=1).set_index("代號")
    close = _num(x["收盤"])
    return pd.DataFrame({"name": x["名稱"].str.strip(), "open": _num(x["開盤"]), "high": _num(x["最高"]), "low": _num(x["最低"]),
                         "close": close, "value": _num(x["成交金額"]), "volume": _num(x["成交股數"]), "pe": np.nan, "ref": close - _num(x["漲跌"])})


@lru_cache(maxsize=64)  # both accounts read the same files; a month of missed days fits
def quotes(board: str, day: pd.Timestamp) -> pd.DataFrame:
    """One board's official file of one day, by code. `ref`: the price the day's limits count from, not given on an ex-date."""
    if board == "main":
        j = _get(f"{TWSE}afterTrading/MI_INDEX?date={day:%Y%m%d}&type=ALLBUT0999&response=json").json()
        x, dated = twse_quotes(j), j.get("date") == f"{day:%Y%m%d}"
    else:
        j = _get(f"{TPEX}afterTrading/otc?date={day:%Y/%m/%d}&type=EW&response=json").json()
        x, dated = tpex_quotes(j), (j.get("tables") or [{}])[0].get("date") == f"{day.year - 1911}/{day:%m/%d}"
    if len(x):
        x = x[x.index.str.fullmatch(CODE)].sort_index()
    rows, priced = LEAST[board]
    if not dated or len(x) < rows or (x["close"] > 0).mean() < priced:
        raise RuntimeError(f"the {board} file of {day.date()} is not complete yet ({len(x)} stocks)")
    if board == "main" and (x["pe"] > 0).mean() < 0.5:
        raise RuntimeError(f"the main file of {day.date()} has no P/E yet")
    return x


@lru_cache(maxsize=8)
def resets(first: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    """Dividends, capital reductions and par changes from `first` to `last` on both boards: the close before and the new reference price."""
    out = []
    for kind, (main, tpex) in RESETS.items():
        j = _get(f"{TWSE}{main}?startDate={first:%Y%m%d}&endDate={last:%Y%m%d}&response=json").json()
        if j.get("stat") != "OK" and "沒有符合" not in str(j.get("stat")):
            raise RuntimeError(f"TWSE's {kind} list failed: {str(j.get('stat'))[:60]}")
        k = _get(f"{TPEX}{tpex}?startDate={first:%Y/%m/%d}&endDate={last:%Y/%m/%d}&response=json").json()
        if str(k.get("stat")).lower() != "ok" or "data" not in (k.get("tables") or [{}])[0]:
            raise RuntimeError(f"TPEx's {kind} list failed: {str(k.get('stat'))[:60]}")
        out += [(roc(r[0]), r[1].strip(), kind, r[3], r[4]) for r in [*(j.get("data") or []), *k["tables"][0]["data"]]]
    x = pd.DataFrame(out, columns=["date", "code", "kind", "prev", "ref"])
    x["prev"], x["ref"] = _num(x["prev"]), _num(x["ref"])
    x = x[(x["prev"] > 0) & (x["ref"] > 0) & x["code"].str.fullmatch(CODE) & (x["date"] >= first) & (x["date"] <= last)]
    return x.drop_duplicates(["date", "code", "kind"]).reset_index(drop=True)


# ── monthly sales ──
Sales = tuple[pd.DataFrame, pd.DataFrame]  # sales of the month and of the same month a year before, TWD thousand, months x codes


@lru_cache(maxsize=1)
def seed() -> Sales:
    with np.load(CONFIG / "tw_sales.npz") as z:
        months, codes = pd.PeriodIndex(z["months"], freq="M"), z["codes"].astype(str)
        rev = z["rev"].astype("float64")
        py = z["py"].astype("float64")  # stored as the gap to the figure of a year before, which is nearly always 0
        none = float(np.iinfo("int32").min)
        rev[rev == none], py[py == none] = np.nan, np.nan
        py[12:] += np.where(np.isfinite(rev[:-12]), rev[:-12], 0.0)
    return pd.DataFrame(rev, months, codes), pd.DataFrame(py, months, codes)


def published() -> tuple[pd.Timestamp, pd.Period, pd.DataFrame]:
    """The open-data file: the day it was made, its month, and by code `rev`, `last` (the month before) and `py` (a year before)."""
    out, made, months = [], [], set()
    for board in ("L", "O"):
        t = pd.read_csv(io.BytesIO(_get(SALES.format(board)).content), dtype=str, encoding="utf-8-sig")
        t = t[t["公司代號"].str.fullmatch(CODE)]
        if len(t) < 700:
            raise RuntimeError(f"the sales file {board} lists only {len(t)} companies")
        made += t["出表日期"].unique().tolist()
        months |= set(t["資料年月"])
        out.append(pd.DataFrame({"rev": _num(t["營業收入-當月營收"]), "last": _num(t["營業收入-上月營收"]),
                                 "py": _num(t["營業收入-去年當月營收"])}).set_axis(t["公司代號"], axis=0))
    if len(months) != 1:
        raise RuntimeError(f"the two sales files are of different months: {sorted(months)}")
    month = months.pop()
    x = pd.concat(out)
    return min(map(roc, made)), pd.Period(f"{int(month[:-2]) + 1911}-{month[-2:]}", "M"), x[~x.index.duplicated()]


def add(sales: Sales, month: pd.Period, x: pd.DataFrame) -> Sales:
    """One more month. Its column for the month before corrects that month and fills in who was late."""
    rev, py = (t.reindex(index=t.index.union([month]), columns=t.columns.union(x.index)) for t in sales)
    rev.loc[month], py.loc[month] = x["rev"], x["py"]
    if month - 1 in rev.index:
        old = rev.loc[month - 1]
        fix = x["last"].reindex(rev.columns)
        rev.loc[month - 1] = fix.where(fix.notna() & ((fix > 0) | old.notna()), old)
        if month - 13 in rev.index:
            py.loc[month - 1] = py.loc[month - 1].fillna(rev.loc[month - 13])
    return rev, py


def sales(month: pd.Period, final: pd.Timestamp) -> Sales:
    """25 months to `month`. Raises until the exchanges' file of this month was made on `final` or later and is nearly complete."""
    path = CACHE / f"sales_{month}.parquet"
    new = None
    if month not in seed()[0].index and not path.exists():
        made, got, new = published()
        if got != month or made < final:
            raise RuntimeError(f"the sales of {month} are not final yet: the file is of {got}, made on {made.date()}")
    have = seed()
    for f in sorted(CACHE.glob("sales_*.parquet")):
        p = pd.Period(f.stem[6:], "M")
        if p not in seed()[0].index and p <= month:
            have = add(have, p, pd.read_parquet(f))
    if new is not None:
        before = have[0].loc[month - 1].dropna().index if month - 1 in have[0].index else pd.Index([])
        if len(before) and (share := before.isin(new.index[new["rev"].notna()]).mean()) < FULL:
            raise RuntimeError(f"only {share:.0%} of the companies have published their sales of {month}")
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        new.to_parquet(tmp)
        tmp.replace(path)
        have = add(have, month, new)
    want = pd.period_range(month - 24, month, freq="M")
    if len(lost := want.difference(have[0].dropna(how="all").index)):
        raise RuntimeError(f"no sales figures for {', '.join(map(str, lost))}: the files show one month and these were missed")
    return have[0].loc[want], have[1].loc[want]


# ── the rule ──
def score(kind: str, now: pd.DataFrame, back: pd.Series, moved: pd.DataFrame, sold: Sales) -> pd.Series:
    """The score of every stock in the list. now: the board on the signal day; back: its closes six months before; moved: resets since then."""
    codes = now.index
    rev, py = (t.reindex(columns=codes) for t in sold)
    with np.errstate(all="ignore"):
        yoy = (rev / py - 1).where(py > 0)
        year, high, near = yoy.iloc[-13:-1], rev.iloc[:-1], slice(-4, -1)
        f = pd.DataFrame({
            "sue": ((yoy.iloc[-1] - year.mean()) / year.std()).where(year.notna().all()),
            "rec": (rev.iloc[-1] / high.max()).where(high.notna().all()),
            "acc1": yoy.iloc[-1] - (rev.iloc[near].sum(skipna=False) / py.iloc[near].sum(skipna=False) - 1),
            "yoy": yoy.iloc[-1]})
        if (now["pe"] > 0).any():
            f["ep"] = (1 / now["pe"]).where(now["pe"] > 0, 0.0)
        was, step = back.reindex(codes), np.log(moved["prev"] / moved["ref"]).groupby(moved["code"]).sum()
        f["mom6"] = now["close"].where(now["close"] > 0) / was.where(was > 0) * np.exp(step.reindex(codes).fillna(0.0)) - 1
    f = f.replace([np.inf, -np.inf], np.nan)
    ok = (now["value"] >= MIN_VALUE) & f["sue"].notna() & f["rec"].notna()
    ranks = f[ok].rank(pct=True)
    return ranks[[k for k in FACTS[kind] if k in ranks]].mean(axis=1)


def ranking(s: pd.Series) -> list[str]:
    return list(s.dropna().sort_index().sort_values(ascending=False, kind="stable").index)


def targets(ranked: list[str], held: dict[str, float], names: int, keep: int, buyable: Any, sellable: Any) -> dict[str, float]:
    """The share of the account each stock should have after this open. held: the shares now; buyable, sellable: can this code trade."""
    place = {c: i for i, c in enumerate(ranked)}
    stay = sorted((c for c in held if place.get(c, math.inf) < keep * names), key=place.__getitem__)[:names]
    stuck = [c for c in held if c not in stay and not sellable(c)]
    want, n = set(stay), len(stay) + len(stuck)
    for c in ranked:
        if n >= names:
            break
        if c in want or c in stuck:
            continue
        n += 1  # a place whose stock opens limit-up stays in cash
        if buyable(c):
            want.add(c)
    goal = {c: 1 / names for c in ranked if c in want}
    for c in stay:
        if (goal[c] > held[c] and not buyable(c)) or (goal[c] < held[c] and not sellable(c)):
            goal[c] = held[c]
    locked = {c: held[c] for c in stuck}
    if (total := sum(goal.values()) + sum(locked.values())) > 1:
        goal = {c: w * (1 - sum(locked.values())) / (total - sum(locked.values())) for c, w in goal.items()}
    return goal | locked


def tick_size(p: float) -> float:
    return next((t for top, t in ((10, 0.01), (50, 0.05), (100, 0.1), (500, 0.5), (1000, 1.0)) if p < top), 5.0)


def _open(q: pd.Series | None) -> float:
    return next((float(q[k]) for k in ("open", "close") if q[k] > 0), math.nan) if q is not None else math.nan


def can_trade(q: pd.Series | None, other: pd.Series | None, before: float) -> tuple[bool, bool]:
    """(can be bought, can be sold) at this open. q, other: the stock on its own board and on the other one; before: its last close."""
    if q is None or not q["open"] > 0:
        return False, _open(other) > 0
    ref = float(q["ref"]) if q["ref"] > 0 else before
    if not ref > 0:
        return True, True  # back from a halt without a reference price: no limit to compare with, as reviewed
    up, down = ref * (1 + LIMIT), ref * (1 - LIMIT)
    up, down = math.floor(up / tick_size(up) + 1e-6) * tick_size(up), math.ceil(down / tick_size(down) - 1e-6) * tick_size(down)
    return not q["open"] >= up - 1e-9, not q["open"] <= down + 1e-9


# ── the account ──
def _board(b: sb.Book) -> str:
    return b.rule.rsplit("-", 1)[1]


def _boards(board: str, day: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    return quotes(board, day), quotes("tpex" if board == "main" else "main", day)


def _row(x: pd.DataFrame, code: str) -> pd.Series | None:
    return x.loc[code] if code in x.index else None


def bars(L: dict[str, Any], own: pd.DataFrame, other: pd.DataFrame, moved: pd.DataFrame, day: pd.Timestamp) -> dict[str, pd.Series]:
    """The day of every held stock for `stock_book.play`: prices from either board, dividends in cash, other resets as splits."""
    out = {}
    for s, p in L["positions"].items():
        code = s.split(".")[0]
        q = next((r for r in (_row(own, code), _row(other, code)) if r is not None and r["close"] > 0), None)
        if _row(own, code) is not None or _row(other, code) is not None:
            p["seen"] = str(day.date())
        today = moved[(moved["code"] == code) & (moved["date"] == day)]
        cash = today[(today["kind"] == "div") & (today["prev"] > today["ref"])]
        split = float((today["prev"] / today["ref"]).drop(cash.index).prod())
        if q is not None and today.empty and abs((q["ref"] if q["ref"] > 0 else q["close"]) / p["price"] - 1) > LIMIT + 0.02:
            if not q["ref"] > 0:
                raise RuntimeError(f"{s} was reset on {day.date()} and no list of the exchanges says why")
            split = p["price"] / float(q["ref"])  # a change of shares outside the lists: the exchange's own new reference price
        if q is None and today.empty:
            continue
        close = float(q["close"]) if q is not None else float(today["ref"].iloc[-1])
        out[s] = pd.Series({"open": q["open"] if q is not None else math.nan, "high": q["high"] if q is not None else close,
                            "low": q["low"] if q is not None else close, "close": close, "volume": q["volume"] if q is not None else 0.0,
                            "div": float((cash["prev"] - cash["ref"]).sum()), "split": split if abs(split - 1) > 1e-9 else 0.0})
    return out


def trade(b: sb.Book, L: dict[str, Any], own: pd.DataFrame, other: pd.DataFrame, day: str) -> None:
    """The month's orders at this open, sales first. Without a plan (the stop rule) everything that can be sold is sold."""
    plan = L["plan"] or {"rank": [], "names": 1, "keep": 1, "unread": [], "close": {}}
    key = {s.split(".")[0]: s for s in L["positions"]}
    need = set(key) | set(plan["rank"])
    last = {c: L["positions"][s]["price"] for c, s in key.items()}
    px = {c: next((v for v in (_open(_row(own, c)), _open(_row(other, c))) if v > 0), last.get(c, math.nan)) for c in need}
    able = {c: can_trade(_row(own, c), _row(other, c), plan["close"].get(c) or last.get(c, math.nan)) for c in need}
    worth = L["cash"] + sum(L["positions"][s]["qty"] * px[c] for c, s in key.items())
    held = {c: L["positions"][s]["qty"] * px[c] / worth for c, s in key.items()}
    goal = targets(plan["rank"], held, plan["names"], plan["keep"], lambda c: able[c][0], lambda c: able[c][1] and c not in plan["unread"])

    def extra(money: float) -> float:
        return max(FLOOR - COMMISSION * money, 0.0)

    gap = {c: goal.get(c, 0.0) - held.get(c, 0.0) for c in need}
    gap = {c: g for c, g in gap.items() if abs(g) * worth >= px[c] or (g and c not in goal)}  # a share or more, or all of it
    cost = sum(abs(g) * worth * (FEE + tick_size(px[c]) / px[c]) + TAX * max(-g, 0.0) * worth + extra(abs(g) * worth) for c, g in gap.items())
    for side in (-1, 1):
        for c in (c for c in [*key, *plan["rank"]] if c in gap):
            g = gap.pop(c) if gap[c] * side > 0 else 0.0
            if not g:
                continue
            s = key.get(c) or c + SUFFIX[_board(b)]
            have = L["positions"][s]["qty"] if c in key else 0.0
            shares = have if c not in goal else math.floor(abs(goal[c] * (worth - cost) / px[c] - have) + 1e-9)
            if shares <= 0:
                continue
            slip = tick_size(px[c]) + extra(shares * px[c]) / shares
            book = replace(b, slip=lambda _, __, slip=slip: slip)
            if side < 0:
                sb._sell(book, L, s, shares, px[c], day, "stop rule" if L["killed"] else f"left the first {plan['names'] * plan['keep']}")
            elif sb._buy(book, L, s, shares * (px[c] + slip) * (1 + FEE) + 1e-6, px[c], day):
                p, q = L["positions"][s], _row(own, c)
                p.setdefault("open", px[c])
                p["name"], p["seen"] = q["name"] if q is not None else p.get("name", c), day


def play(b: sb.Book, L: dict[str, Any], board: str, moved: pd.DataFrame, day: pd.Timestamp) -> None:
    """One session: dividends and splits, the month's orders at the open, the mark at the close."""
    before, stopped, L["orders"] = L["equity"], L["killed"], []
    if not L["positions"] and not L["plan"]:
        sb.play(b, L, {}, str(day.date()))
        return
    own, other = _boards(board, day)
    today = bars(L, own, other, moved, day)
    sb.play(b, L, today, str(day.date()))  # without orders: it has no minimum fee and no limit prices
    for s in [s for s, p in L["positions"].items() if (day - pd.Timestamp(p["seen"])).days > GONE]:
        sb._sell(replace(b, slip=lambda *_: 0.0), L, s, L["positions"][s]["qty"], LEFT * L["positions"][s]["price"], str(day.date()), "left the exchange")
    if L["plan"] or stopped:
        trade(b, L, own, other, str(day.date()))
        L["plan"] = None
    for s, p in L["positions"].items():
        q = next((r for r in (_row(own, s.split(".")[0]), _row(other, s.split(".")[0])) if r is not None and r["close"] > 0), None)
        p["price"] = float(q["close"]) if q is not None else p["price"]
    L["equity"] = L["cash"] + sum(p["qty"] * p["price"] for p in L["positions"].values())
    for p in L["positions"].values():
        p["weight"] = round(p["qty"] * p["price"] / L["equity"], 4)
    L["peak"] = max(L["peak"], L["equity"])
    L["days"][-1] |= {"equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4), "names": len(L["positions"]),
                      "invested": round(1 - L["cash"] / L["equity"], 4)}


# ── the clock ──
def closed(day: date) -> bool:
    return day.weekday() >= 5 or day.isoformat() in config()["closed"]


def due_day(b: sb.Book, now: float) -> pd.Timestamp:
    """The last trading day whose files should be out by now."""
    d = datetime.fromtimestamp(now, TAIPEI)
    day = d.date()
    if d < datetime.combine(day, sb.VENUE["tw"]["close"], TAIPEI) + timedelta(hours=b.ready):
        day -= timedelta(days=1)
    while closed(day):
        day -= timedelta(days=1)
    return pd.Timestamp(day)


def next_open(day: pd.Timestamp) -> float:
    d = day.date() + timedelta(days=1)
    while closed(d):
        d += timedelta(days=1)
    return datetime.combine(d, sb.VENUE["tw"]["open"], TAIPEI).timestamp()


def signal(days: pd.DatetimeIndex, month: pd.Period) -> pd.Timestamp | None:
    """The first session on or after the 11th of a month."""
    got = days[(days.to_period("M") == month) & (days.day >= SEASON)]
    return got[0] if len(got) else None


def decide(board: str, held: list[str], sig: pd.Timestamp) -> dict[str, Any]:
    """What the next open is judged by: the ranking at the close of `sig`, best first, as far down as a held stock may fall."""
    month = sig.to_period("M")
    kind, names, keep = choice(board, sig.year)
    past = sessions((month - 6).start_time, (month - 6).start_time)
    back = signal(past, month - 6)
    if back is None:
        raise RuntimeError(f"no session on or after the {SEASON}th in {month - 6}")
    own, old = quotes(board, sig), quotes(board, back)
    sold = sales(month - 1, month.start_time + pd.Timedelta(days=SEASON - 1))
    s = score(kind, own, old["close"], resets(back + pd.Timedelta(days=1), sig), sold)
    late = set(config()["late_filers"])
    ranked = ranking(s.drop(s.index.intersection(list(late))))
    if len(ranked) < max(150, 2 * names):
        raise RuntimeError(f"only {len(ranked)} stocks could be ranked on {sig.date()}")
    top = ranked[:keep * names]
    out = sold[0].iloc[-1]
    return {"signal": str(sig.date()), "score": kind, "names": names, "keep": keep, "ranked": len(ranked), "rank": top,
            "close": {c: float(own.at[c, "close"]) for c in top}, "name": {c: own.at[c, "name"] for c in top},
            # a held company whose figure is missing is left alone for the month: a gap in the file is no reason to sell
            "unread": [c for c in held if c not in late and not np.isfinite(out.get(c, np.nan))]}


def orders(board: str, L: dict[str, Any], plan: dict[str, Any]) -> list[dict[str, Any]]:
    """The plan as the screen shows it, as if every stock could trade at the open."""
    key = {s.split(".")[0]: s for s in L["positions"]}
    goal = targets(plan["rank"], {c: L["positions"][s].get("weight", 0.0) for c, s in key.items()}, plan["names"], plan["keep"],
                   lambda c: True, lambda c: c not in plan["unread"])
    why = f"sales of the month before {plan['signal']}"
    return [{"sym": key.get(c) or c + SUFFIX[board], "at": "open", "to": round(w, 4), "name": plan["name"].get(c), "why": why} for c, w in goal.items()] + [
        {"sym": s, "at": "open", "sell": 1.0, "why": f"left the first {plan['names'] * plan['keep']}"} for c, s in key.items() if c not in goal]


def advance(b: sb.Book, L: dict[str, Any], now: float) -> None:
    """Play every new session, then rank once a month while the next open is still ahead. A missed evening is made up on the next one."""
    board, due = _board(b), due_day(b, now)
    if L["cash"] is None:
        L["cash"] = L["equity"] = L["peak"] = b.equity0
    last = pd.Timestamp(L["last"] or due)
    days = sessions(min(last, due), due)
    new = days[(days > last) & (days <= due)] if L["since"] else days[:0]
    moved = resets(new[0], new[-1]) if len(new) and (L["positions"] or L["plan"]) else pd.DataFrame(columns=["date", "code", "kind", "prev", "ref"])
    for d in new:
        play(b, L, board, moved, d)
    opens = next_open(due)
    if due not in days and now < opens:
        raise RuntimeError(f"TWSE does not list {due.date()} as a session yet (or it was closed)")
    L["checked"] = str(due.date())
    if L["killed"]:
        L["plan"], L["orders"] = None, [{"sym": s, "at": "open", "sell": 1.0, "why": "stop rule"} for s in L["positions"]]
        return
    month = due.to_period("M")
    sig = signal(days[days <= due], month)
    if L["month"] is None and sig is not None and (due - sig).days > JOIN:
        L["month"] = str(month)  # a new account waits for the next signal
    if sig is None or L["month"] == str(month) or due not in days:
        return
    if now >= opens:
        L["late"] += 1
        return
    plan = decide(board, [s.split(".")[0] for s in L["positions"]], sig)
    if time.time() >= opens and now > time.time() - 86_400:  # the Mac slept through it: the next evening makes it up
        L["late"] += 1
        return
    L |= {"plan": plan, "month": str(month), "orders": orders(board, L, plan), "made": now, "since": L["since"] or now,
          "last": L["last"] or str(due.date())}


BLANK = sb.BLANK | {"plan": None, "month": None}
NOTE = "One bet with the other Taiwan book: with real money the two share one budget."


def _book(board: str, tier: str, halt: float, **tested: Any) -> sb.Book:
    return sb.Book(rule=f"tw-sales-{board}", file=f"tw_sales_{board}.json", venue="tw", decide=lambda session, ledger: [], tier=tier,
                   equity0=3_000_000.0, ready=3.5, halt_pct=halt, tested=tested)  # halt: 1.25 x the tested fall, as in round 19


MAIN = _book("main", "WIN", 77, year_pct=25.6, sharpe=1.05, max_drawdown_pct=61.7, window="2007-01 to 2026-12-23, reviewer's rebuild",
             note=f"It once lost 61.7% of its money (2008). Plan on 15 to 18% a year. {NOTE}")
SECOND = _book("tpex", "MOONSHOT", 53, year_pct=28.2, sharpe=1.0, max_drawdown_pct=42.7, window="2015-01 to 2026-12-23, reviewer's rebuild",
               note=f"Most of it could be matched by holding Taiwan's market with borrowed money. {NOTE}")
BOOKS = (MAIN, SECOND)


def tick(now: float | None = None) -> None:
    """`stock_book.tick` with this module's own accounts."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    for b in BOOKS:
        old = copy.deepcopy(BLANK) | bot._read(b.file, {})
        if sb.L_done(old) or t < old["next_try"] or old["checked"] == str(due_day(b, t).date()) or bot.lid_closed():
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


def status() -> list[dict[str, Any]]:
    return [sb.status(b) | {"currency": "TWD"} for b in BOOKS]
