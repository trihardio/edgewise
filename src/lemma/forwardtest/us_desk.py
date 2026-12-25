"""US Desk on paper (round 23, lab us_desk): three ways to buy American companies that just reported, in one account.

- Drift: small companies ($50m to $2bn) whose accounts rank very high, held 10, 21 or 42 sessions. 54 versions at once (3 sizes, score over
  .97, .98 or .99, 3 holds, 10 or 20 places), each with an equal part of the account. While IWM trails SPY a holding in TWM, a fund that gains
  2% when small companies lose 1%, pays for a fall of all small companies.
- Report Day: companies of $500m or more that reported between 15:55 and 9:00. Bought in the opening auction, sold in the closing auction.
- Session Reports: the same for reports of 9:00 to 15:25, bought at that close and sold at the next one, with free cash only.
Everywhere the results must have come out at most two sessions before (an 8-K notice with item 2.02). None found: not bought.

Two scores, both the share of a year's reports that rank lower: `g` for the next 21 sessions, `s` for the day after the report; `z` ranks their
sum. The models are the lab's, refitted each January (scripts/research/round23/wire_us_desk.py). Unlike the older Filing Drift accounts this one
scores every size itself, so nothing depends on their picks; it uses their reader, their list of new reports and their market data.

Money: nothing is borrowed. Drift comes first with its TWM, then Report Day, then Session Reports. Orders for Report Day stay under 0.1% of the
stock's daily money and Session Reports under 0.3%, in dollars, so a larger account earns less.

The reviewer: it holds, but the opening price decides it, and the gain fades within minutes. So an order that is not ready at 9:28 is not made, and
the bid and ask after the open are written beside the fills. A sale at the closing auction pays a quarter of the half-spread when the order is
under a quarter of the usual auction, else all of it (review_costs_stocks).

Not as in the test: insider buying is read only for companies under $2bn that rank over .90; the day score has not seen reports after 11 September 2026.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import time
from collections import Counter
from dataclasses import replace
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import filing_drift as fd
from lemma.forwardtest import filing_drift_fast as ff
from lemma.forwardtest import filing_drift_fresh as fresh
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round23"
CACHE = bot.ROOT / "data/cache/us_desk"  # scan.json: the reports and their scores; past.parquet: the answers of the last 260 sessions
BANDS = ((5e7, 3e8), (3e8, 2e9), (5e7, 2e9))
VERSIONS = [(lo, hi, cut, hold, places) for lo, hi in BANDS for cut in (0.97, 0.98, 0.99) for hold in (10, 21, 42) for places in (10, 20)]
LARGE, TIGHT = 5e8, 0.005                  # Report Day and Session Reports: company value from, half-spread under
CUTS, BEST = (0.90, 0.95, 0.98), (5, 10, 20)
CAP = {"*": 0.001, "+": 0.003}             # largest order as a share of the stock's daily money. "*" marks a Report Day holding, "+" a Session one
COST = {"*": 0.00075, "+": 0.0005}         # a side beside the 0.05% fee: 25 and 20 basis points a round trip
OPEN_WORSE = 0.001                         # a small company's opening is charged this much worse
AUCTION = 0.069                            # usual closing auction of a small company as a share of its daily money (review_costs_stocks, 20,825 days)
FUND, BAND = "TWM", 0.01                   # changed only when it is off by more than this share of the account
NEAR = 0.90
SCORES = [f"r{i}" for i in range(16)]      # 12 answers of the month score, then 4 of the day score
EMPTY: dict[str, Any] = {"reports": {}, "listed": None, "asked": 0.0, "quotes": {}, "missed": [], "gaps": [], "picks": [], "until": 0.0, "error": None, "odd": None}


# ── the scores ──
@lru_cache(maxsize=2)
def model(year: int) -> dict[str, np.ndarray]:
    try:
        with np.load(CONFIG / f"us_desk_{year}.npz") as z:
            return dict(z)
    except FileNotFoundError:
        raise RuntimeError(f"no models for {year}: run wire_us_desk.py models") from None


def trail(year: int) -> int:
    """The hedge picked for that year: IWM behind SPY over this many sessions; 0 means always on."""
    got = json.loads((CONFIG / "us_desk.json").read_text(encoding="utf-8"))["hedge"].get(str(year))
    if got is None:
        raise RuntimeError(f"no hedge picked for {year}: run wire_us_desk.py hedge")
    return int(got)


def part(m: dict[str, np.ndarray], what: str, v: np.ndarray) -> list[float]:
    """Four answers of one model for the facts `v`: trees and ridge, on all facts and on the accounts alone."""
    out = []
    for kind in ("all", "acct"):
        cols, edges, ridge, feat, cut, leaf = (m[f"{what}_{kind}_{k}"] for k in ("cols", "edges", "ridge", "feat", "cut", "leaf"))
        b = np.array([1 + min(int(np.searchsorted(e, w)), 30) if np.isfinite(w) else 0 for e, w in zip(edges, v[cols], strict=True)])
        t, at = np.arange(len(feat)), np.zeros(len(feat), int)
        for depth in range(4):
            node = (1 << depth) - 1 + at
            f = feat[t, node]
            at = 2 * at + ((f >= 0) & (b[f] > cut[t, node]))
        out += [leaf[t, at].sum() / (len(t) / 150), np.where(b > 0, (b - 16) / 16, 0) @ ridge]  # 150 trees a seed
    return out


def answers(x: dict[str, float], year: int) -> np.ndarray:
    """The 16 answers for one report."""
    m = model(year)
    v = np.array([x[n] for n in m["names"]], "f4")
    return np.array([y for what in ("g10", "g21", "g42", "s") for y in part(m, what, v)], "f4")


def memory() -> pd.DataFrame:
    """The answers of past reports; a lost file starts again from the lab's table."""
    if (CACHE / "past.parquet").exists():
        return pd.read_parquet(CACHE / "past.parquet")
    with np.load(CONFIG / "us_desk_seed.npz") as z:
        return pd.DataFrame(z["answers"], columns=SCORES).assign(G=z["G"], S=z["S"], Z=z["Z"], cik=np.char.zfill(z["cik"].astype(str), 10),
                                                                day=z["days"][z["day"]].astype(str))


def window(past: pd.DataFrame, a: int) -> dict[str, np.ndarray]:
    """The sorted answers and sums of the reports of the 250 sessions before session number `a`."""
    s = uf.sessions()
    w = past[(past["day"] >= str(s[a - fd.WINDOW].date())) & (past["day"] < str(s[a].date()))]
    if len(w) <= fd.ENOUGH:
        raise RuntimeError(f"only {len(w)} scored reports before {s[a].date()}: too few to rank against")
    return {k: np.sort(w[k].to_numpy()) for k in (*SCORES, "G", "S", "Z")}


def rank(ans: np.ndarray, win: dict[str, np.ndarray]) -> dict[str, float]:
    """g, s and z, and the three sums they are ranked from."""
    def below(k: str, x: float) -> float:
        return float(np.searchsorted(win[k], x) / len(win[k]))

    each = [below(k, x) for k, x in zip(SCORES, ans, strict=True)]
    G, S = sum(each[:12]), sum(each[12:])
    g, s = below("G", np.float32(G - 1e-6)), below("S", np.float32(S - 1e-6))  # the stored sums are rounded
    return {"g": g, "s": s, "z": below("Z", np.float32(s + g - 1e-6)), "G": G, "S": S, "Z": s + g}


def look(cik: str, report: str, b: pd.DataFrame, iwm: pd.DataFrame, a: int, day: str, win: Any, spreads: dict[str, list[float]]) -> Any:
    """Score one report, as `filing_drift.look` with this account's models. "late": the SEC's data does not have it yet; None: not scored."""
    m = fd.market(b, iwm, a)
    if not m["px"] >= fd.MIN_PRICE:
        return None
    raw = fd.numbers(cik)
    if report.encode() not in raw:
        return "late" if raw else None
    data, cover = json.loads(raw), dict[str, float]()
    for x in data["facts"].get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", []):
        if x["val"] > 1e5 and (pd.Timestamp(x["filed"]) - pd.Timestamp(x["end"])).days < 200:
            cover[x["filed"]] = max(cover.get(x["filed"], 0.0), float(x["val"]))
    mc = uf.shares(sorted(cover.items()), uf.sessions()[a]) * m["held"]
    f = fd.accounts(data, report, day) if mc >= fd.SMALL else None
    if f is None or not np.isfinite(f["roa"]):
        return None
    c = fd.company(cik)
    if not c["insiders"]:  # the tested companies are those whose insiders report
        return None
    news, year = fd.notices(c["notices"], m["over"], a), uf.sessions()[a + 1].year
    ans = answers(fd.inputs(f, m, mc, news, {"i_val": 0.0, "i_n": 0}), year)
    r = rank(ans, win)
    if max(r["g"], r["s"], r["z"]) > NEAR and mc < BANDS[1][1]:
        since = str(uf.sessions()[a - 64].date())
        rows = [uf.purchases(uf._get(f"edgar/data/{int(cik)}/{x}.txt").decode("latin-1")) for x, filed in c["insiders"] if since <= filed <= day]
        ans = answers(fd.inputs(f, m, mc, news, fd.insiders([q for q in rows if q and q["cik"] == cik], mc, a)), year)
        r = rank(ans, win)
    return r | {"ans": ans, "mc": mc, "half": fd.half(m["half"], mc, spreads)[1], "dv": m["dv"], "age": int(news["g_age"]) if news["g_age"] <= fresh.LOOK else None}


# ── the reports ──
def gather(S: dict[str, Any], now: float, stop: float) -> None:
    """New reports from the list that Filing Drift, first auction, keeps, then `sweep`. What goes wrong there is shown and does not hold up the scores."""
    F = ff.load()
    if now - F["polled"] > fresh.QUIET:  # shortcut: it stops when both first-auction accounts hit their stop; then call ff.read_feed here
        raise RuntimeError("the scan of Filing Drift, first auction, stands still")
    for accn, r in F["reports"].items():
        if accn not in S["reports"] and now < ff.deadline(pd.Timestamp(r["session"]), r["how"]):
            S["reports"][accn] = {k: r[k] for k in ("cik", "at", "filed", "session", "how")} | {"state": "wait", "next": 0.0}
    try:
        sweep(S, now, stop)
    except Exception as e:
        log.exception("US desk: the SEC's list of the day could not be read")
        S["asked"], S["odd"] = now, f"{type(e).__name__}: {str(e)[:150]}"


def sweep(S: dict[str, Any], now: float, stop: float) -> None:
    """Once an evening: reports in the SEC's list of the day that the feed missed."""
    F = ff.load()
    due = uf.sessions()[uf.sessions().searchsorted(sb.session_due(BOOK, now), side="right") - 1]
    day, entry = str(due.date()), uf.after(due)
    if S["listed"] == day or now < S["asked"] + sb.RETRY or not fd.closes(due) + 3600 * fd.BOOK.ready <= now < ff.deadline(entry, "open"):
        return
    if not uf.index_days(due.date() - pd.Timedelta(days=1), due.date()):  # not out yet, or a holiday of the SEC alone
        S["asked"] = now
        return
    known, S["odd"] = uf.listed(due.date()), None
    for _, cik, _, path in uf.day_index(due.date(), fd.FORMS):
        accn = path.split("/")[-1][:-4]
        if accn in S["reports"] or accn in F["reports"] or cik not in known:
            continue
        if time.monotonic() > stop:
            return
        try:
            at = ff.accepted(F, cik, day)
        except Exception as e:  # the others go on; this one is asked again in half an hour
            log.exception("US desk: company %s", cik)
            S["asked"], S["odd"] = now, f"{type(e).__name__}: {str(e)[:150]}"
            continue
        session, how = ff.fill(at)
        S["reports"][accn] = {"cik": cik, "at": str(at), "filed": day, "session": str(session.date()), "how": how, "next": 0.0,
                              "state": "wait" if session == entry else "past"}
    if not S["odd"]:
        S["listed"] = day


def score(S: dict[str, Any], now: float, stop: float) -> None:
    """Score the waiting reports, the nearest auction first. What is not ready is tried again until its auction."""
    todo: dict[tuple[float, str], dict[str, dict[str, Any]]] = {}
    for accn, r in S["reports"].items():
        if r["state"] not in ("wait", "scored") or r.get("again") or (r["state"] == "scored" and r["how"] == "close"):
            continue
        ends = ff.deadline(pd.Timestamp(r["session"]), r["how"])
        if r["state"] == "wait" and now >= ends:
            r["state"] = "missed" if r.get("why") != "no price" else "none"
            if r["state"] == "missed":
                ff.miss(S, r["session"], r.get("sym", r["cik"]), r.get("why", "not read in time"))
        elif r["state"] == "wait" and now >= max(r["next"], fd.closes(uf.sessions()[fd._at(r["session"]) - 1]) + 3600 * BOOK.ready):
            todo.setdefault((ends, r["session"]), {})[accn] = r
        elif r["state"] == "scored" and ends - 1500 <= now < ends and not told(r) and max(r["g"], r["s"], r["z"]) > NEAR:
            a = fd._at(r["session"]) - 1  # the results may have come out after the report
            age = fd.notices(fd.company(r["cik"])["notices"], np.zeros(130), a)["g_age"]
            r |= {"again": True, "age": int(age) if age <= fresh.LOOK else None}
    if not todo:
        return
    past, spreads, rows = memory(), fd.memory()[1]["spreads"], []
    try:
        for (_, session), some in sorted(todo.items()):
            a = fd._at(session) - 1
            day, known = uf.sessions()[a], uf.listed(pd.Timestamp(now, unit="s", tz=uf.NY).date())
            win = window(past, a)
            for r in some.values():
                r |= {"sym": known[r["cik"]][0]} if r["cik"] in known else {"state": "none"}
            price = ff.prices(day, sorted({r["sym"] for r in some.values() if r["state"] == "wait"}))
            for accn, r in some.items():
                if r["state"] != "wait":
                    continue
                if time.monotonic() > stop:
                    return
                r["tries"] = r.get("tries", 0) + 1
                r["next"], b = now + ff.RETRY * r["tries"], price.get(r["sym"])
                if b is None or b.empty or b.index[-1] < uf.sessions()[a - 5]:
                    r["why"] = "no price"
                    continue
                if day not in b.index:
                    r["why"] = f"no price of {day.date()}"
                    continue
                try:
                    x = look(r["cik"], accn, b, price["IWM"], a, r["filed"], win, spreads)
                except Exception as e:  # one odd report must not hold up the others
                    log.exception("US desk: %s", r["sym"])
                    r["why"] = f"{type(e).__name__}: {str(e)[:120]}"
                    continue
                if x == "late":
                    r["why"] = "its figures are not in the SEC's data"
                elif x is None:
                    r["state"] = "none"
                else:
                    rows.append(dict(zip(SCORES, x.pop("ans"), strict=True)) | {k: x.pop(k) for k in "GSZ"} | {"cik": r["cik"], "day": str(day.date())})
                    r |= x | {"state": "scored", "made": max(now, time.time()) if now > time.time() - 86_400 else now}
    finally:
        if rows:
            new = pd.DataFrame(rows).astype(dict.fromkeys([*SCORES, *"GSZ"], "f4"))
            past = past[past["day"] >= str(uf.sessions()[fd._at(new["day"].max()) - fd.WINDOW - 10].date())]
            CACHE.mkdir(parents=True, exist_ok=True)
            pd.concat([past, new], ignore_index=True).drop_duplicates(["day", "cik"], keep="last").to_parquet(CACHE / "past.tmp", index=False)
            os.replace(CACHE / "past.tmp", CACHE / "past.parquet")


# ── what to trade ──
def told(r: dict[str, Any]) -> bool:
    """The results came out, and at most two sessions before."""
    return r["age"] is not None and r["age"] < fresh.OLD


def overnight(r: dict[str, Any]) -> bool:
    """Accepted from five minutes before a close on. A report of the last half hour before is no Report Day trade."""
    at = pd.Timestamp(r["at"])
    return at.normalize() not in uf.sessions() or at.time() <= ff.clock(9) or at.tz_localize(uf.NY).timestamp() >= fd.closes(at.normalize()) - 300


def weights(rows: list[dict[str, Any]]) -> list[tuple[dict[str, Any], float]]:
    """27 versions with an equal part each: by z, s or g, over .90, .95 or .98, the best 5, 10 or 20 of the day, 1/n in each."""
    w: Counter[int] = Counter()
    for k in "zsg":
        order = sorted(range(len(rows)), key=lambda i: -rows[i][k])
        for cut in CUTS:
            for n in BEST:
                for i in order[:n]:
                    if rows[i][k] > cut:
                        w[i] += 1 / n / (3 * len(CUTS) * len(BEST))
    return [(rows[i], x) for i, x in w.most_common()]


def base(name: str) -> str:
    return name.rstrip("*+")


def part_of(name: str) -> str:
    return "Hedge" if name == FUND else {"*": "Report Day", "+": "Session Reports"}.get(name[-1], "Drift")


def small(L: dict[str, Any]) -> float:
    """Money in the small companies."""
    return sum(p["qty"] * p["price"] for s, p in L["positions"].items() if base(s) == s and s != FUND)


def plan(S: dict[str, Any], L: dict[str, Any], session: pd.Timestamp) -> list[dict[str, Any]]:
    """The orders of `session`, from the reports scored before their auction and what is held. Cash is counted down in the order of the money."""
    day, P, eq = str(session.date()), L["positions"], L["equity"]
    if L["killed"]:
        return [{"sym": s, "at": "close", "sell": 1.0, "why": "stop rule"} for s in P]
    h = L["hedge"] if L["hedge"] and L["hedge"]["for"] == day else None
    held = P[FUND]["qty"] * P[FUND]["price"] if FUND in P else 0.0
    each = 1.5 if h and h["on"] else 1.0  # a dollar of a small company brings half a dollar of TWM
    free = L["cash"] + (held - (each - 1) * small(L) if h else 0.0)
    rows = [r for r in S["reports"].values() if r["state"] == "scored" and told(r) and r["session"] == day and r["made"] < ff.deadline(session, r["how"]) and L["since"] <= r["made"]]
    rows = list({r["sym"]: r for r in sorted(rows, key=lambda r: (r["how"], r["g"]))}.values())  # two reports of one company on a day: the opening before the close, then the better one
    lots = list(L["lots"])

    def drift(some: list[dict[str, Any]], at: str) -> list[dict[str, Any]]:
        nonlocal free
        out, full, have = [], Counter(x["v"] for x in lots), {(x["v"], x["sym"]) for x in lots}
        for r in sorted(some, key=lambda r: -r["g"]):
            mine = []
            for v, (lo, hi, cut, _, places) in enumerate(VERSIONS):
                if not (r["g"] > cut and lo <= r["mc"] < hi and r["half"] < fd.MAX_HALF) or full[v] >= places or (v, r["sym"]) in have:
                    continue
                part = eq / len(VERSIONS) / places
                w = min(part, free / each)
                if w >= 0.2 * part:
                    free -= w * each
                    full[v] += 1
                    mine.append((v, w))
            if mine:
                out.append({"sym": r["sym"], "at": at, "buy": sum(w for _, w in mine) / eq, "lots": mine, "half": r["half"], "until": r["until"],
                            "cost": r["half"] + (OPEN_WORSE if at == "open" else 0.0), "why": f"accounts rank above {100 * r['g']:.1f}% of a year's reports"})
        return out

    def quick(some: list[dict[str, Any]], at: str, mark: str) -> list[dict[str, Any]]:
        nonlocal free
        want = [(r, min(w * eq, CAP[mark] * r["dv"])) for r, w in weights([r for r in some if r["mc"] >= LARGE and r["half"] < TIGHT and r["dv"] > 0])]
        part = min(1.0, max(free, 0.0) / max(sum(w for _, w in want), 1e-9))
        free -= part * sum(w for _, w in want)
        return [{"sym": r["sym"] + mark, "at": at, "buy": part * w / eq, "cost": COST[mark], "why": f"reported {r['at'][:16]}, ranks {r['g']:.2f} for a month, {r['s']:.2f} for a day"}
                for r, w in want if part * w > 0]

    for r in rows:
        r["until"] = str(uf.after(session, fresh.OLD - 1 - r["age"]).date()) if r["age"] < fresh.OLD - 1 else day
    out = drift([r for r in rows if r["how"] == "open"], "open")
    if h:
        to = (each - 1) * (small(L) + sum(o["buy"] for o in out) * eq) / eq
        if abs(to - held / eq) > BAND or (not to and held):
            out.append({"sym": FUND, "at": "open", "to": to, "cost": 0.0, "why": h["why"]})
    day_trades = quick([r for r in rows if r["how"] == "open" and overnight(r)], "open", "*")
    free += sum(o["buy"] for o in day_trades) * eq
    out += day_trades + [{"sym": o["sym"], "at": "close", "sell": 1.0, "cost": COST["*"], "why": "sold the same day"} for o in day_trades]
    # the close: sales first, their money can be used again
    for s in [s for s in P if s.endswith("+")]:
        out.append({"sym": s, "at": "close", "sell": 1.0, "cost": COST["+"], "why": "held one session"})
        free += P[s]["qty"] * P[s]["price"]
    opened = {o["sym"] for o in out if "lots" in o}  # a sale is a share of the holding, new shares included: old lots wait for the next close
    for s in dict.fromkeys(x["sym"] for x in lots if x["due"] <= day and x["sym"] not in opened):
        n = [x["n"] for x in lots if x["sym"] == s and x["due"] > day]
        part = 1 - sum(n) / sum(x["n"] for x in lots if x["sym"] == s) if n else 1.0
        out.append({"sym": s, "at": "close", "sell": part, "why": "its 10, 21 or 42 sessions are over"})
        free += part * P[s]["qty"] * P[s]["price"]
    lots = [x for x in lots if x["due"] > day or x["sym"] in opened] + [{"v": v, "sym": o["sym"]} for o in out for v, _ in o.get("lots", [])]
    late = [r for r in L["wait"] if r["until"] >= day and r["sym"] not in {x["sym"] for x in rows}]
    return out + drift([r for r in rows if r["how"] == "close"] + late, "close") + quick([r for r in rows if r["how"] == "close"], "close", "+")


def play(L: dict[str, Any], S: dict[str, Any], bars: dict[str, Any], usual: dict[str, float], bill: float, d: pd.Timestamp) -> None:
    """One session on real bars by `stock_book.play`. `usual`: a stock's middling daily money over 20 sessions."""
    day = str(d.date())
    L["cash"] *= 1 + bill / 252
    for x in L["lots"]:
        if (bar := bars.get(x["sym"])) is not None and bar.get("split", 0) > 0:
            x["n"] *= bar["split"]
    L["orders"] = orders = plan(S, L, d)
    quotes, cost = S.get("quotes", {}).get(day, {"open": {}, "close": {}}), {}
    L["spreads"] = {"day": day, "seen": {o["sym"]: quotes[o["at"]].get(o["sym"]) for o in orders if "lots" in o}}
    for o in orders:
        s = o["sym"]
        if "lots" in o and (q := fd.seen(L, s, day)):
            o["cost"] = q["half"]
        elif "cost" not in o:  # a small company in the closing auction
            p = L["positions"][s]
            o["cost"] = p.get("half", 0.0) / (4 if o["sell"] * p["qty"] * p["price"] <= 0.25 * AUCTION * usual.get(s, 0.0) else 1)
        cost[s, o["at"]] = max(o["cost"], cost.get((s, o["at"]), 0.0))
    names = {*L["positions"], *(o["sym"] for o in orders)}
    today = {s: bars[base(s)] for s in names if base(s) in bars}
    before, closed = {s: p["paid"] for s, p in L["positions"].items()}, len(L["trades"])

    def slip(s: str, price: float) -> float:
        first = (s, "open") in cost and price == float(today[s]["open"])
        return price * cost.get((s, "open" if first else "close"), 0.0)

    sb.play(replace(BOOK, slip=slip), L, today, day)
    sold = {o["sym"] for o in orders if "sell" in o} - {o["sym"] for o in L["orders"]}  # nobody could trade it: the lots stay due
    L["lots"] = [x for x in L["lots"] if (x["due"] > day or x["sym"] not in sold) and x["sym"] in L["positions"]]
    L["wait"] = [r for r in L["wait"] if r["until"] > day]
    for o in [o for o in orders if "lots" in o]:
        s, p = o["sym"], L["positions"].get(o["sym"])
        if s not in today or not today[s]["volume"] > 0:
            r = next((r for r in [*S["reports"].values(), *L["wait"]] if r.get("sym") == s and r.get("until") == o["until"]), None)
            if r and o["until"] > day and r not in L["wait"]:
                L["wait"].append({k: r[k] for k in ("sym", "g", "mc", "half", "until")})
            continue
        paid = p["paid"] - (0.0 if p["day"] == day else before[s]) if p else 0.0
        if paid <= 0:  # less than one share
            continue
        L["wait"] = [r for r in L["wait"] if r["sym"] != s]
        shares, total = paid / (float(today[s][o["at"]]) * (1 + o["cost"]) * (1 + sb.VENUE["us"]["buy"])), sum(w for _, w in o["lots"])
        L["lots"] += [{"v": v, "sym": s, "n": shares * w / total, "due": str(uf.after(d, VERSIONS[v][3]).date())} for v, w in o["lots"]]
        p |= {"half": max(o["half"], p.get("half", 0.0)), "quote": quotes[o["at"]].get(s)}
    for t in L["trades"][closed:]:
        t |= {"sym": base(t["sym"]), "part": part_of(t["sym"]), "quote": quotes["open"].get(base(t["sym"]))}


# ── the account ──
def advance(L: dict[str, Any], S: dict[str, Any], now: float) -> None:
    """Play every new session, then decide on TWM for the next open."""
    due = sb.session_due(BOOK, now)
    if L["since"] is None:
        model(due.year), trail(due.year)
        L |= {"since": now, "last": str(due.date()), "checked": str(due.date()), "cash": BOOK.equity0, "equity": BOOK.equity0, "peak": BOOK.equity0}
        return
    since, ends = pd.Timestamp(L["checked"]), ff.deadline(uf.after(due), "open")
    names = {base(s) for s in L["positions"]} | {r["sym"] for r in L["wait"]} | {
        r["sym"] for r in S["reports"].values() if r["state"] == "scored" and L["checked"] < r["session"] <= str(due.date()) and max(r["g"], r["s"], r["z"]) > NEAR}
    frames = fd.bars("SPY", ["^IRX", "IWM", FUND, *sorted(names - {FUND})], due - pd.Timedelta(days=300), due)
    if not {"SPY", "IWM", "^IRX", FUND} <= set(frames):
        raise RuntimeError("no SPY, IWM, TWM or T-bill bars")
    frames = {s: f.loc[:due] for s, f in frames.items()}
    days, bills = frames["SPY"].index, frames["^IRX"]["close"] / 100
    week = uf.sessions()[max(fd._at(since) + 1, fd._at(due) - 4):]
    if len(gap := week[week <= due].difference(days)) and now < ends:
        raise RuntimeError(f"no {gap[0].date()} bar for SPY yet")
    for d in days[days > since]:
        lost = {s for s in names | {FUND} if s not in frames or d not in frames[s].index}
        partly = len(lost) > 0.2 * max(len(names), 5)
        if (partly or FUND in lost) and now < ends:
            raise RuntimeError(f"no {d.date()} bars for {', '.join(sorted(lost)[:5])}")
        past = {s: f.loc[:d].iloc[:-1].tail(20) for s, f in frames.items() if s in names}
        play(L, S, {s: f.loc[d] for s, f in frames.items() if d in f.index}, {s: float((f["close"] * f["volume"]).median()) for s, f in past.items() if len(f) >= 10},
             float(bills[bills.index < d].iloc[-1]), d)
        for s, p in list(L["positions"].items()):
            if base(s) not in lost:
                p |= {"idle": 0, "closes": [round(float(x), 4) for x in frames[base(s)]["close"].loc[:d].tail(25)]}
            elif not partly:
                p["idle"] = p.get("idle", 0) + 1
                if p["idle"] >= fd.GONE and p.get("closes"):
                    p["spread_in"] = fd.UNSEEN
                    fd.drop(L, s, str(d.date()))
                    L["trades"][-1] |= {"sym": base(s), "part": part_of(s), "quote": None}
                    L["lots"] = [x for x in L["lots"] if x["sym"] != s]
    L["checked"] = str(due.date())
    if due in days:
        entry, n = uf.after(due), trail(uf.after(due).year)
        on = ff.behind(frames, f"trail{n}") if n else True
        L["hedge"] = {"for": str(entry.date()), "on": on, "why": f"small companies are {'behind' if on else 'not behind'} the S&P over {n} sessions" if n else "on all year"}


BLANK = sb.BLANK | {"lots": [], "wait": [], "hedge": None, "spreads": {}}
BOOK = sb.Book(rule="us-desk", file="us_desk.json", venue="us", decide=lambda session, ledger: [], tier="WIN", equity0=100_000.0,
               halt_pct=15,  # 1.25 x 9 is 11, and no account stops before 15
               tested={"year_pct": 34.5, "sharpe": 2.97, "max_drawdown_pct": 9, "window": "2016 to 2026-12-21",
                       "note": "the reviewer's rebuild, $100,000 in 2016 left to grow, dead companies in; at twice the cost 24.5%. The code that trades here, with TWM "
                               "and closing auctions, makes 35.9%, Sharpe 3.16, worst fall 8% on the same table"},
               ready=1.5)


def load() -> dict[str, Any]:
    return copy.deepcopy(EMPTY) | ff.load(CACHE)


def tick(now: float | None = None) -> None:
    """One guarded look: bid and ask of today's fills, new reports for up to 20 seconds, then the account."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    was = copy.deepcopy(BLANK) | bot._read(BOOK.file, {})
    if sb.L_done(was) or bot.lid_closed():
        return
    S = load()
    before = copy.deepcopy(S)
    ff.quotes(S, [{"checked": was["checked"], "orders": [o | {"sym": base(o["sym"])} for o in was["orders"] if "buy" in o]}], t)
    if t >= S["until"] and was["since"]:
        try:
            stop = time.monotonic() + ff.BITE
            gather(S, t, stop)
            score(S, t, stop)
            S["until"], S["error"] = 0.0, S["odd"]
        except Exception as e:  # shown by status and tried again
            log.exception("US desk: the reports could not be read")
            S["until"], S["error"] = t + ff.RETRY, f"{type(e).__name__}: {str(e)[:150]}"
    ff.tidy(S, t)
    if S != before:
        ff.save(S, CACHE)
    L = copy.deepcopy(was)
    if t >= L["next_try"] and L["checked"] != str(sb.session_due(BOOK, t).date()):
        try:
            advance(L, S, t)
            L["error"], L["next_try"] = None, 0.0
        except Exception as e:  # shown on the ledger and tried again; the account stays as it was
            log.exception("%s paper job failed", BOOK.file)
            L = copy.deepcopy(was) | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
    if L["checked"] and (orders := json.loads(json.dumps(plan(S, L, uf.after(L["checked"]))))) != L["orders"]:
        L["orders"], L["made"] = orders, t
    if L != was:
        with bot._lock() as got:
            if got and copy.deepcopy(BLANK) | bot._read(BOOK.file, {}) == was:
                bot._write(BOOK.file, L)


def status() -> dict[str, Any]:
    """For the API. Reads files only. `parts`: closed trades of the three parts and their mean result in percent."""
    s, L, S = sb.status(BOOK), copy.deepcopy(BLANK) | bot._read(BOOK.file, {}), load()
    parts = {k: [t["ret_pct"] for t in L["trades"] if t.get("part") == k] for k in ("Drift", "Report Day", "Session Reports")}
    return s | {"positions": [{k: v for k, v in p.items() if k not in ("closes", "idle")} | {"symbol": base(p["symbol"])} for p in s["positions"]],
                "orders": [{k: v for k, v in o.items() if k != "lots"} | {"sym": base(o["sym"])} for o in s["orders"]], "error": s["error"] or S["error"],
                "hedge": L["hedge"], "missed": S["missed"][-10:], "parts": {k: {"closed": len(v), "mean_pct": round(float(np.mean(v)), 2) if v else None} for k, v in parts.items()}}
