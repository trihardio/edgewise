"""Nine Jakarta books in one account, with and without a do-not-hold list (round 21, lab "vetoes", as rebuilt by its reviewer).

Leaders ten and five, Neural ten and three, Vote, Trend State, Rescue, Quarter Opener and Event Book each get a ninth of the money. Their
rules are the live modules' own functions. Each rule keeps a shadow account of Rp 100m inside this ledger, as in the review, and the real
account of Rp 100m copies what the nine shadows trade: a stock they traded today moves to the sum of their holdings, at their prices, in
whole lots. So wishes for one stock are added up before they are rounded to lots of 100 shares.

A flagged stock is never bought and is sold at the next open; its place goes to the book's next name. Neural ten and three only look every
fifth session, so they sell a flagged stock then. For Quarter Opener and the Event Book a flag only stops the buy. The flags:
- a director or commissioner sold, by the ownership filings on idx.id: 40 sessions;
- the stock joined LQ45 or IDX30, by the exchange's daily summary: 240 sessions; it left one of them: 120 sessions;
- in 2027 also: the letter E (negative equity) appeared in the last 240 sessions. The exchange dropped that letter on 30 November 2026,
  so no new ones come, and the reviewer's "letter E while it shows" has nothing left to read.
`config/round21/idx_ban.json` holds each year's choice and the flags of the past year.

The twin account trades the same nine books without the list. The review measured the difference between the two, not the level.

Differences from the review: money is evened out between the books only when a stock is traded, not daily for free (evened out monthly,
the reviewer's returns give 48.4% a year instead of 47.0%). An index change is seen in the evening of its first day, one session later
than announced; flags one session late changed nothing in the review. News for the Event Book after the evening is bought one session
late: 31% a year instead of 37% on that one book. Without the letter E the list's 47.0% becomes 46.2%, against 43.0% for the twin.
"""

from __future__ import annotations

import copy
import io
import json
import logging
import math
import re
import time
import urllib.parse
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from functools import lru_cache, partial
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.brief import data
from lemma.data.snapshot import idx_tick
from lemma.forwardtest import bot, idx_leaders, idx_panel
from lemma.forwardtest import idx_events as ev
from lemma.forwardtest import idx_neural as nn
from lemma.forwardtest import idx_trend_state as ts
from lemma.forwardtest import idx_vote as iv
from lemma.forwardtest import quarter_opener as qo
from lemma.forwardtest import stock_book as sb

log = logging.getLogger(__name__)
FIXED = json.loads((Path(__file__).resolve().parents[3] / "config/round21/idx_ban.json").read_text(encoding="utf-8"))
INDEX = {"LQ45": (5, "6GHSUX", 45), "IDX30": (6, "48BDFHKMNQRS", 30)}  # place in the summary's remark, letters of a member, names
LIQUID = 1e9                  # rupiah a day: the review read the filings of these stocks only
SHADOW = 1e8
Orders = list[dict[str, Any]]


# ── the do-not-hold list ──
LINE = re.compile(r"(Pembelian|Penjualan|Pelaksanaan[\w ]*|Hibah|Waris\w*|Lainnya|Pengalihan\w*|Konversi\w*|Dividen\w*)\s+(Ya|Tidak)\s+"
                  r"(?:Tidak Langsung|Langsung)\s+.*?\s*([\d.]+,\d\d)\s+(?:Saham\s+\w+|\S+\s+\S+)\s+([\d.]+,\d\d)\s+"
                  r"\d{2}\W{0,4}\w{3}\W{0,4}\d{4}\s*(.*?)(?=(?:Pembelian|Penjualan|Pelaksanaan|Hibah|Waris|Lainnya|Pengalihan|Konversi|Dividen)"
                  r"[\w ]*\s+(?:Ya|Tidak)\s+(?:Tidak Langsung|Langsung)|Pemberi Kuasa|Saya bertanggung|$)")
KINDS = re.compile(r"\b(Pembelian|Penjualan|Hibah|Waris|Lainnya|Pengalihan|Pelaksanaan|Repo|Penjaminan|Konversi|Dividen)\b")
LOAN = re.compile(r"repo|gadai|jaminan")
PAY = re.compile(r"pojk|mesop|msop|esop|remunerasi|tantiem|bonus|insentif|program|otoritas jasa")
BROKER = re.compile(r"SEKURITAS|SECURITIES", re.IGNORECASE)


def _number(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def read_filing(text: str) -> dict[str, Any]:
    """The facts of one ownership filing (the exchange's form since November 2025). Raises when the form does not say them."""
    def get(pattern: str) -> str:
        if not (m := re.search(pattern, text)):
            raise RuntimeError("an ownership filing without the usual fields")
        return m.group(1).strip()

    body = text.split("REPORT OF OWNERSHIP")[0]
    body = body[max(body.find("Tujuan"), 0):]
    return {"who": get(r"Nama[^\n:]*: *(.+)"), "insider": get(r"Anggota Direksi/Dewan Komisaris : (.+)"),
            "before": _number(get(r"Jumlah Saham Sebelum Transaksi : ([\d.,]+)")),
            "after": _number(get(r"Jumlah Saham Setelah Transaksi : ([\d.,]+)")),
            "types": sorted(set(KINDS.findall(body))), "body": " ".join(body.split())[:700]}


def director_sold(f: dict[str, Any]) -> bool:
    """The lab's test on the trade lines, or a filing whose only kind is a sale: the lab missed 31 of those. No loans, pay plans, brokers."""
    if f["insider"] != "Ya" or BROKER.search(f["who"] or ""):
        return False
    lines = LINE.findall(f["body"])
    money = sum((-1 if k == "Penjualan" else 1) * _number(n) * _number(px) for k, repo, n, px, _ in lines
                if repo != "Ya" and k in ("Pembelian", "Penjualan"))
    why = " ".join(w.strip()[:60] for *_, w in lines).lower()
    if money < 0 and not LOAN.search(why) and not PAY.search(why):
        return True
    text = f["body"].lower()
    return f["types"] == ["Penjualan"] and f["after"] < f["before"] and not LOAN.search(text) and not PAY.search(text)


def _pdf(url: str) -> str:
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(io.BytesIO(ev._get(urllib.parse.quote(urllib.parse.unquote(urllib.parse.urlsplit(url).path)))))
    try:
        return "\n".join(pdf[i].get_textpage().get_text_bounded() for i in range(len(pdf))).replace("\r", "")
    finally:
        pdf.close()


def _filings(a: str, b: str) -> list[dict[str, Any]]:
    got = json.loads(ev._get("/primary/ListedCompany/GetAnnouncement", kodeEmiten="", emitenType="*", indexFrom=0, pageSize=1000,
                             dateFrom=a.replace("-", ""), dateTo=b.replace("-", ""), lang="id", keyword="setiap perubahan kepemilikan"))
    if len(got["Replies"]) < int(got["ResultCount"]):
        raise RuntimeError(f"idx.id gave {len(got['Replies'])} of {got['ResultCount']} ownership filings")
    return got["Replies"]


def read_sales(flags: dict[str, Any], session: pd.Timestamp, liquid: set[str]) -> None:
    """Adds the director sales filed since the last look. A filing counts at that day's close until 16:00, later at the next one's."""
    replies = _filings(flags["filings"][:10], session.date().isoformat())
    for r in sorted(replies, key=lambda r: r["pengumuman"]["TglPengumuman"]):
        p = r["pengumuman"]
        t, code = p["TglPengumuman"], (p["Kode_Emiten"] or "").strip()[:4]
        files = [x for x in r.get("attachments") or [] if ".pdf" in (x["FullSavePath"] or "").lower()]
        if t <= flags["filings"] or code not in liquid or not files:
            continue
        if not str(files[0]["OriginalFilename"]).startswith("LK-"):  # a company's own letter: the review could not read those either
            flags["unread"] = [*flags["unread"], f"{code} {t[:10]}"][-20:]
            continue
        if director_sold(read_filing(_pdf(files[0]["FullSavePath"]))):
            at = pd.Timestamp(t)
            flags["rows"].append(["dirsell", code, str((at.normalize() + pd.Timedelta(days=int(at.hour >= 16))).date())])
        time.sleep(0.5)
    flags["filings"] = max([flags["filings"], *(r["pengumuman"]["TglPengumuman"] for r in replies)])


def read_index(flags: dict[str, Any], days: pd.DatetimeIndex) -> None:
    """Adds who joined and left LQ45 and IDX30 in the sessions since the last look."""
    for d in days[days > pd.Timestamp(flags["index"]["day"])]:
        rows = [(r["StockCode"], r["Remarks"] or "") for r in data._official("GetStockSummary", d)]
        if not rows:
            raise RuntimeError(f"the exchange's summary of {d.date()} is not out yet")
        now = {"day": d.date().isoformat()}
        for name, (at, letters, n) in INDEX.items():
            now[name] = sorted(c for c, rem in rows if len(rem) == 30 and rem[at] in letters)
            if len(now[name]) != n:
                raise RuntimeError(f"the summary of {d.date()} marks {len(now[name])} stocks as {name}: its letters may have changed")
            for kind, a, b in (("join", now, flags["index"]), ("leave", flags["index"], now)):
                flags["rows"] += [[kind, c, now["day"]] for c in sorted(set(a[name]) - set(b[name]))]
        flags["index"] = now
        time.sleep(0.5)


def flagged(rows: list[list[str]], days: pd.DatetimeIndex, year: int) -> dict[str, str]:
    """{code: why} at the close of the last of `days`. A flag set on day d counts from the first close on or after d, for n sessions."""
    if str(year) not in FIXED["lists"]:
        raise RuntimeError(f"no do-not-hold list for {year}: run wire_idx_ban.py's January choice first")
    longest: dict[str, int] = {}
    for kind, n in FIXED["lists"][str(year)]:
        longest[kind] = max(n, longest.get(kind, 0))
    words = {"dirsell": "a director sold", "join": "joined LQ45 or IDX30", "leave": "left LQ45 or IDX30", "letE": "got the letter E"}
    out: dict[str, str] = {}
    for kind, code, d0 in rows:
        since = len(days) - days.searchsorted(pd.Timestamp(d0))  # sessions from the flag to now, both included
        if 0 < since <= longest.get(kind, 0):
            out[code] = f"{words[kind]} ({d0})"
    return out


def update(L: dict[str, Any], session: pd.Timestamp) -> dict[str, str]:
    p = idx_panel.load(session)
    value = (p["close"] * p["volume"]).fillna(0).tail(20).median()
    flags = L["flags"]
    read_index(flags, p["index"].index)
    read_sales(flags, session, set(value.index[value >= LIQUID].str[:4]))
    old = str((session - pd.Timedelta(days=400)).date())
    flags["rows"] = [r for r in flags["rows"] if r[2] >= old]
    return flagged(flags["rows"], p["index"].index, session.year)


# ── the nine books: (session, shadow ledger, banned tickers) -> orders ──
def _leaders(slots: int, pyramid: bool, session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    x = idx_leaders._session(session).copy()
    hit = x.index.isin(list(ban))
    x.loc[hit, "buy"], x.loc[hit, "ma100"] = np.nan, np.inf
    return idx_leaders.orders(x, L, slots, pyramid)


def _neural(n: int, gated: bool, session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    if (r := nn.ranking(session)) is None:
        return []
    ranked, value, breadth = r
    return nn.orders(ranked[~ranked.index.isin(list(ban))], value, breadth, list(L["positions"]), n, gated)


@lru_cache(maxsize=1)
def _votes(session: pd.Timestamp) -> tuple[dict[str, float], dict[str, float]]:
    """What the sixty voters want, and each stock's value a day. The voters are read from the Vote Book's file, which is not written here."""
    p = idx_panel.load(session)
    if p["index"]["close"].isna().any():
        raise RuntimeError("the IHSG history has a gap")
    m = iv.frames(p, nn.exchange(p))
    D, saved = iv.signals(m), iv.FIXED["seed"]
    if iv.STATE.exists():
        kept = json.loads(iv.STATE.read_text(encoding="utf-8"))
        if kept["seed"] == saved["day"] and pd.Timestamp(kept["day"]) <= session:
            saved = kept
    want = iv.target(iv.play(saved, m, D)["books"], session.year)
    return want, dict(zip(D["names"], D["value"][-1].tolist(), strict=True))


def _vote(session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    want, value = _votes(session)
    quoted = idx_panel.load(session)["close"].iloc[-1]  # a name Yahoo lacks cannot be traded
    want = {s: x for s, x in want.items() if quoted.get(s, 0) > 0 or s in L["positions"]}
    left = {s: x for s, x in want.items() if s not in ban}
    grow = min(iv.STRETCH, sum(want.values()) / sum(left.values())) if left else 1.0  # the freed money goes to the other names
    return iv.orders({s: x * grow for s, x in left.items()}, value, L)


@lru_cache(maxsize=2)
def _trends(session: pd.Timestamp, rescue: bool) -> dict[str, Any]:
    A = ts.adjusted(idx_panel.load(session))
    F = ts.facts(A, state=not rescue)
    if rescue:
        ts._context(session)
        F["ok"] = F["ok"] & ts.fires(A, F["ok"])
        F = ts.rank(F)
    return F


def _trend(rescue: bool, session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    F = _trends(session, rescue)
    hit = np.isin(F["names"], list(ban))
    F = F | {k: np.where(hit, np.nan, F[k]) for k in ("mom", "calm", "sum")} | {k: np.where(hit, 1e12, F[k]) for k in ("s100", "s200", "hh")}
    return ts.orders(F, L, "rescue" if rescue else "trend", SHADOW)


def _opener(session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    """`quarter_opener.decide` with the banned names taken out of the finished ranking, so the next ones move up."""
    p = idx_panel.load(session)
    days = p["index"].index
    out: Orders = [{"sym": s, "sell": 1.0, "at": "open", "why": f"held {qo.HOLD} sessions"} for s, h in L["positions"].items()
                   if (days > pd.Timestamp(h["day"])).sum() >= qo.HOLD - 1]
    turn, late = qo.quarter(qo.next_session(session)) != qo.quarter(session), qo.quarter(days[-2]) != qo.quarter(session)
    if late and any(h["day"] == session.date().isoformat() for h in L["positions"].values()):
        late = False
    if not (turn or late):
        return out
    known = days if turn else days[:-1]
    best = _openers(session, known[-1])
    best = best[~best.index.isin(list(ban))].head(qo.NAMES)
    if len(best) < qo.NAMES:
        raise RuntimeError(f"only {len(best)} stocks can be ranked")
    return out + [{"sym": s, "buy": 1 / qo.NAMES, "max_value": float(qo.ADV * r["value"]), "at": "open", "why": "best for the new quarter"}
                  for s, r in best.iterrows() if s not in L["positions"]]


@lru_cache(maxsize=1)
def _openers(session: pd.Timestamp, last: pd.Timestamp) -> pd.DataFrame:
    p = idx_panel.load(session)
    known = p["index"].index[p["index"].index <= last]
    w = qo.official(known[-400:])
    paid = p["div"].reindex(known) / p["close"].reindex(known).ffill() * w["close"].ffill()
    return qo.ranking(w, paid, qo.foreign_banks(last))


def _events(session: pd.Timestamp, L: dict[str, Any], ban: set[str]) -> Orders:
    feed = L["feed"]
    ev.refresh(feed, time.time())
    ahead = pd.Timestamp(datetime.fromtimestamp(sb.next_open(ev.BOOK, session), ev.WIB).date())
    return [o for o in ev.orders(ev._session(session), L, feed, ahead) if "buy" not in o or o["sym"] not in ban]


# ── the account ──
@dataclass(frozen=True)
class Part:
    book: sb.Book                                                      # the live book, for its clock and its name
    decide: Callable[[pd.Timestamp, dict[str, Any], set[str]], Orders]
    says: str


PARTS = {
    "leaders10": Part(idx_leaders.BOOKS[0], partial(_leaders, 10, False), "Leaders"),
    "leaders5": Part(idx_leaders.BOOKS[1], partial(_leaders, 5, True), "Leaders Five"),
    "neural10": Part(nn.RANK, partial(_neural, 10, True), "Neural Rank"),
    "neural3": Part(nn.THREE, partial(_neural, 3, False), "Neural Three"),
    "vote": Part(iv.BOOK, _vote, "Vote"),
    "trend": Part(ts.TREND, partial(_trend, False), "Trend State"),
    "rescue": Part(ts.RESCUE, partial(_trend, True), "Rescue"),
    "opener": Part(qo.BOOK, _opener, "Quarter Opener"),
    "events": Part(ev.BOOK, _events, "Event Book"),
}
WINDOW = "2022-01 to 2026-12-21, flags chosen each January, reviewer's rebuild"


def _never(session: pd.Timestamp, L: dict[str, Any]) -> Orders:
    raise NotImplementedError("this account is moved by `advance` below, not by stock_book")


# Stop rules: 1.25 x the reviewer's worst falls of 13.6% and 16.3%. Set on 2026-12-24, before the first trade.
BAN = sb.Book(rule="idx-nine-do-not-hold", file="idx_ban.json", venue="idx", decide=_never, halt_pct=17, tier="MOONSHOT", equity0=1e8,
              tested={"year_pct": 47.0, "sharpe": 2.92, "max_drawdown_pct": 13.6, "window": WINDOW})
PLAIN = sb.Book(rule="idx-nine-books", file="idx_nine.json", venue="idx", decide=_never, halt_pct=20, tier="MOONSHOT", equity0=1e8,
                tested={"year_pct": 43.0, "sharpe": 2.72, "max_drawdown_pct": 16.3, "window": WINDOW})
BOOKS = (BAN, PLAIN)


def begin(L: dict[str, Any]) -> None:
    """A new ledger: nine empty shadows, the flags of the seed day, and the Event Book's titles so far (read from the live book, once)."""
    L["cash"] = L["equity"] = L["peak"] = 1e8
    L["parts"] = {k: copy.deepcopy(sb.BLANK) | {"cash": SHADOW, "equity": SHADOW, "peak": SHADOW} for k in PARTS}
    L["parts"]["events"]["feed"] = ev._feed() | {"opened": {}}
    L["flags"] = {k: copy.deepcopy(FIXED[k]) for k in ("filings", "index", "rows")} | {"unread": []}


def _bars(L: dict[str, Any], since: pd.Timestamp) -> tuple[sb.Bars, sb.Bars]:
    """Yahoo's bars for the index and every stock in play, and the Quarter Opener's own, which open at the day's average price."""
    names = {k: {n.split("#")[0] for n in [*p["positions"], *(o["sym"] for o in p["orders"])]} for k, p in L["parts"].items()}
    index = sb.VENUE["idx"]["index"]
    rest = sb.yahoo([index, *sorted(set().union(*names.values(), L["positions"]))], since)
    return rest, qo.bars([index, *sorted(names["opener"])], since) if names.get("opener") else {}


def play(b: sb.Book, L: dict[str, Any], bars: dict[str, pd.Series], average: dict[str, pd.Series], day: str) -> None:
    """One session: the shadows first, on their own rules, then the real account copies what they traded, sales first."""
    if L["killed"]:
        sb.play(b, L, bars, day)
        return
    before = L["equity"]
    want: dict[str, float] = {}
    deals: dict[str, list[tuple[float, float]]] = {}
    for k, part in PARTS.items():
        S, mine, fills = L["parts"][k], average if k == "opener" else bars, []
        share = before / len(PARTS) / S["equity"]
        see = {n: mine[n.split("#")[0]] for n in {*S["positions"], *(o["sym"] for o in S["orders"])} if n.split("#")[0] in mine}
        split = {n: float(x["split"]) if x.get("split", 0) > 0 else 1.0 for n, x in see.items()}
        had = {n: p["qty"] * split.get(n, 1.0) for n, p in S["positions"].items()}

        def slip(n: str, price: float, fills: list[tuple[str, float]] = fills) -> float:
            fills.append((n, price))  # stock_book asks for the spread once a fill: that is where the price is seen
            return idx_tick(price, sb._idx_cfg()["tick_size_bands"])

        sb.play(replace(part.book, slip=slip, halt_pct=math.inf), S, see, day)
        for n in had.keys() | S["positions"].keys():
            s, now = n.split("#")[0], S["positions"].get(n, {}).get("qty", 0.0)
            want[s] = want.get(s, 0.0) + now * share
            at = [px for m, px in fills if m == n]
            if at and abs(now - had.get(n, 0.0)) > 1e-9:
                deals.setdefault(s, []).append((abs(now - had.get(n, 0.0)) * share, at[-1] if now < had.get(n, 0.0) else at[0]))
    for s in L["positions"]:  # nobody wants it any more, yet our own sale could not fill: try again at the open
        if not want.get(s) and s not in deals and s in bars:
            deals[s], want[s] = [(1.0, float(bars[s]["open"]))], 0.0
    lot, fee, orders, bars = sb.VENUE["idx"]["lot"], 1 + sb.VENUE["idx"]["buy"], [], dict(bars)
    for s, done in deals.items():
        px = sum(q * p for q, p in done) / sum(q for q, _ in done)
        bars[s] = bars[s].copy()
        bars[s]["open"] = px
        split = float(bars[s]["split"]) if bars[s].get("split", 0) > 0 else 1.0
        have, aim = L["positions"].get(s, {}).get("qty", 0.0) * split, round(want[s] / lot) * lot
        why = "; ".join(sorted({f"{PARTS[k].says}: {o['why']}" for k in PARTS for o in L["asked"].get(k, []) if o["sym"].split("#")[0] == s}))
        if aim < have:
            orders.append({"sym": s, "sell": (have - aim) / have + 1e-9, "at": "open", "why": why or "stop"})
        elif aim > have:
            money = (aim - have) * (px + sb._slip(b, s, px)) * fee
            orders.append({"sym": s, "buy": money * (1 + 1e-7) / before, "at": "open", "why": why})
    L["orders"] = orders
    sb.play(b, L, bars, day)
    L["orders"] = []


def ask(b: sb.Book, L: dict[str, Any], session: pd.Timestamp) -> None:
    """The nine rules look at the close of `session`; what they want goes in the shadows, and as a plain list on the ledger."""
    flags = update(L, session) if b is BAN else {}
    ban = {f"{c}.JK" for c in flags}
    price = idx_panel.load(session)["close"].iloc[-1]
    L["asked"], goal, reasons = {}, {}, {}
    for k, part in PARTS.items():
        S = L["parts"][k]
        waiting = S["orders"] = [o for o in S["orders"] if o.get("waits")]
        new = part.decide(session, copy.deepcopy(S) if k != "events" else S, ban)
        for o in new:
            if "sell" in o and o["sym"].split(".")[0] in flags and k != "events" and k != "opener":
                o["why"] = "do not hold: " + flags[o["sym"].split(".")[0]]
        S["orders"] = [o for o in waiting if o["sym"] not in {n["sym"] for n in new}] + new
        S["last"], S["since"] = S["last"] or session.date().isoformat(), S["since"] or time.time()
        L["asked"][k] = [{"sym": o["sym"], "why": o.get("why", "rule")} for o in S["orders"]]
        room = S["cash"] + sum(S["positions"][o["sym"]]["qty"] * S["positions"][o["sym"]]["price"] for o in S["orders"]
                               if o.get("sell") == 1 and o["sym"] in S["positions"])
        worth = {n: p["qty"] * p["price"] for n, p in S["positions"].items()}
        for o in S["orders"]:
            n = o["sym"]
            have = worth.get(n, 0.0)
            if "to" in o:
                worth[n] = o["to"] * S["equity"]
            elif "sell" in o:
                worth[n] = have * (1 - o["sell"])
            else:
                spend = min(o["buy"] * S["equity"], o.get("max_value", math.inf), room)
                room, worth[n] = room - spend, have + spend
            reasons.setdefault(n.split("#")[0], []).append(f"{part.says}: {o.get('why', 'rule')}")
        for n, x in worth.items():
            goal[n.split("#")[0]] = goal.get(n.split("#")[0], 0.0) + x / S["equity"] / len(PARTS)
    lots = {s: round(float(x * L["equity"] / (100 * price[s]))) for s, x in goal.items() if price.get(s, 0) > 0 and x > 0}
    L["fit"] = {"wanted": len([x for x in goal.values() if x > 0]), "fit": len([n for n in lots.values() if n])}
    L["orders"] = [{"sym": s, "to": round(float(goal[s]), 5), "at": "open", "lots": lots.get(s, 0), "why": "; ".join(sorted(set(reasons[s])))}
                   for s in sorted(reasons, key=lambda s: -goal[s])]  # to read, not to fill: `play` works out the real ones
    L["banned"] = flags


def advance(b: sb.Book, L: dict[str, Any], now: float) -> None:
    """`stock_book.advance` for a ledger with nine shadows: play every new session, then ask for the next orders before its open."""
    due, index = sb.session_due(b, now), sb.VENUE["idx"]["index"]
    if L["cash"] is None:
        begin(L)
    since = pd.Timestamp(L["last"] or L["checked"] or due)
    frames, average = _bars(L, since)
    if index not in frames:
        raise RuntimeError("no index bars, so the session list is unknown")
    days = sb.mend(frames.pop(index), since, due).index
    names = set(L["positions"]) | {o["sym"].split("#")[0] for p in L["parts"].values() for o in p["orders"]}
    if L["since"]:
        for d in days[(days > since) & (days <= due)]:
            missing = sorted(s for s in names if s not in frames)
            if len(missing) > 0.2 * max(len(names), 5):
                raise RuntimeError(f"no bars for {', '.join(missing[:5])}")
            row = lambda f, d=d: {s: x.loc[d] for s, x in f.items() if d in x.index and s != index}
            play(b, L, row(frames), row(average), d.date().isoformat())
    opens = sb.next_open(b, due)
    if due not in days:
        if now < opens:
            raise RuntimeError(f"no bar for {due.date()} yet (or a holiday)")
        L["checked"] = due.date().isoformat()  # it was a holiday: the saved orders stay for the next session
        return
    L["checked"] = due.date().isoformat()
    if L["killed"]:
        L["orders"] = [{"sym": s, "sell": 1.0, "at": "open", "why": "stop rule"} for s in L["positions"]]
    elif now >= opens:
        L["late"] += 1
        for p in L["parts"].values():
            p["orders"] = [o for o in p["orders"] if o.get("waits")]
        L["orders"], L["asked"] = [], {}
    else:
        ask(b, L, due)
        if time.time() >= opens and now > time.time() - 86_400:
            raise RuntimeError("the rules were not ready before the open")
        L["since"], L["last"], L["made"] = L["since"] or now, L["last"] or due.date().isoformat(), now


def _tick(b: sb.Book, now: float) -> None:
    """`stock_book.tick` with this module's `advance`."""
    if not bot.settings("idx")["running"]:
        return
    old = copy.deepcopy(sb.BLANK) | bot._read(b.file, {}, "idx")
    if sb.L_done(old) or now < old["next_try"] or old["checked"] == sb.session_due(b, now).date().isoformat() or bot.lid_closed():
        return
    new = copy.deepcopy(old)
    try:
        advance(b, new, now)
        new["error"], new["next_try"] = None, 0.0
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("%s paper job failed", b.file)
        new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": now + sb.RETRY}
    with bot._lock("idx") as got:
        if got and copy.deepcopy(sb.BLANK) | bot._read(b.file, {}, "idx") == old:
            bot._write(b.file, new, "idx")


def tick(now: float | None = None) -> None:
    for b in BOOKS:
        _tick(b, time.time() if now is None else now)


def status() -> list[dict[str, Any]]:
    out = []
    for b in BOOKS:
        L = bot._read(b.file, {}, "idx")
        out.append(sb.status(b) | {"fit": L.get("fit"), "banned": L.get("banned", {}), "unread": L.get("flags", {}).get("unread", [])})
    return out
