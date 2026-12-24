"""Reopen Fade on paper: short a coin when an exchange says its token swap, migration or new network is finished (round 21, lab coin_calendar).

The rule is the reviewer's rebuild, `scripts/research/round21/review_coin_calendar/` (ev1.py, ev2map.py, sim.py), copied and not changed
(tests/test_reopen_fade.py finds its events and plays its trades again):
- Events: a Binance, KuCoin or OKX notice whose title says a token swap, migration, merger, rebrand or ticker change is done, or that the
  integration of a coin on a network is complete and deposits are open. The words are the review's own, wider than the lab's. After a rename the
  new ticker counts. One event a coin in 14 days.
- At the first full hour after the notice: short the coin's USDT perp, long BTC and ETH (or the 15 most traded alts) for the same dollars. Close
  both 168 or 336 hours later. No stop. A coin without a trade in the last hour is left alone: the lab once "shorted" a perp that had closed.
- `config/round21/reopen_fade.json` holds the five settings of each year, a fifth of the account each. A setting puts 25% of its part on an
  event, or 25% x 6% / the coin's daily volatility, 30% at most, and is never more than 100% short.
- Costs as tested: 0.05% plus 0.10% of slippage a side on the coin (1% on memecoins), 0.07% a side on BTC and ETH, 0.12% on alts, real funding.

Upgrade Fade (upgrade_fade.py) shorts the announced hour of an upgrade; this one waits for the notice that a job is finished. The account, its
marking, funding and closing are that book's own functions. The three notice lists are read once an hour, just after the full hour: Binance's
from its public Telegram page (robots.txt closes the notice pages of its website to scripts), KuCoin's and OKX's from their public APIs. An entry may be up
to 24 hours late (the review: 24 hours late did not hurt), later than that it is counted in `missed`. A title that is changed to "completed" over a
day after its notice came out is never seen here, though the backtest took it at the notice's hour.
Titles are data: they are searched for words and coins and nothing in them is followed.
Its own 100,000 USDT account in `reopen_fade.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import html
import json
import logging
import math
import re
import time
from datetime import UTC, datetime
from typing import Any

import numpy as np

from lemma.data import binance_budget
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import event_notices as en
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import upgrade_fade as uf

log = logging.getLogger(__name__)
PICKS = json.loads((bot.ROOT / "config/round21/reopen_fade.json").read_text(encoding="utf-8"))
HOUR, RETRY = 3_600, 300
GAP, LATE = 14 * 24, 24                  # hours between two events of a coin; hours an entry may be late
ALT_EXTRA = 5e-4                         # the review charged 0.12% a side on the alt hedge, upgrade_fade charges 0.07% on any hedge
# 1.25 x the review's worst fall of 11.3% is 14.1; no book stops under 15. Frozen 2026-12-24.
REOPEN = uf.Fade("crypto-reopen-fade", "reopen_fade.json", "reopen", 0.25, 0.30, 15.0, lambda s, f: s[0] == "any" or f["run"] >= -0.10, lambda kind: ("all",))
RULE, FILE, HALT = REOPEN.rule, REOPEN.file, REOPEN.halt
TESTED = {"sharpe": 1.64, "year_pct": 27.9, "max_drawdown_pct": 11.3, "window": "2022-01 to 2026-11-30"}
# read: {exchange: second of the last good look at its list}. done: {notice: its hour}. last_event: {perp: hour}
BLANK: dict[str, Any] = uf.BLANK | {"read": {}}


def picks(now: float) -> list[list[Any]]:
    year = str(datetime.fromtimestamp(now, UTC).year)
    if year not in PICKS:
        raise RuntimeError(f"no settings for {year}: run scripts/research/round21/wire_reopen_fade.py")
    return PICKS[year]


# ── the notices ──
TG = "https://t.me/s/binance_announcements"
KUCOIN = "https://api.kucoin.com/api/v3/announcements?currentPage={}&pageSize=50&annType=latest-announcements&lang=en_US&startTime={}&endTime={}"
OKX = "https://www.okx.com/api/v5/support/announcements?page={}"


def telegram(page: str) -> list[tuple[int, float, str]]:
    """(number, second, first line) of every post on a page of the channel."""
    out = []
    for post in page.split('data-post="')[1:]:
        number = re.match(r"[^/]+/(\d+)", post)
        body = re.search(r'class="tgme_widget_message_text[^>]*>(.*?)</div>', post, re.DOTALL)
        at = re.findall(r'<time datetime="([^"]+)" class="time"', post)
        if number and body and at:
            first = re.split(r"<br\s*/?>", body[1])[0]
            title = re.sub(r"[ \xa0]+", " ", html.unescape(re.sub(r"<[^>]*>", "", first))).strip()
            out.append((int(number[1]), datetime.fromisoformat(at[-1]).timestamp(), title[:300]))
    return out


def notices(ven: str, since: float, now: float) -> list[tuple[float, str]]:
    """(second, title) of one exchange's notices back to `since`. An empty page is a failed answer, never "no notices"."""
    out: list[tuple[float, str]] = []
    since = max(since, now - 29 * 24 * HOUR)  # KuCoin answers for a month at most
    before, last = "", False
    for n in range(1, 21):
        if ven == "binance":
            posts = telegram(en.fetch(TG + before))
            rows = [(t, x) for _, t, x in posts]
            before = f"?before={min(k for k, _, _ in posts)}" if posts else ""
        elif ven == "kucoin":
            j = json.loads(en.fetch(KUCOIN.format(n, int(since * 1000), int(now * 1000))))
            if j.get("code") != "200000":
                raise RuntimeError(f"code {j.get('code')}")
            rows = [(a["cTime"] / 1000, a["annTitle"]) for a in j["data"]["items"]]
            last = n >= j["data"]["totalPage"]  # this list is asked for the span itself: its last page is the end
        else:
            j = json.loads(en.fetch(OKX.format(n)))
            if j.get("code") != "0":
                raise RuntimeError(f"code {j.get('code')}")
            rows = [(int(a["businessPTime"]) / 1000, a["title"]) for a in j["data"][0]["details"]]
        if not rows:
            raise RuntimeError(f"page {n} of the notices is empty")
        out += rows
        if last or min(t for t, _ in rows) < since:
            return [r for r in out if r[0] >= since]
        time.sleep(1)
    raise RuntimeError("the notices do not reach back to the last look")


DONE = re.compile(r"\b(?:completed|completes|complete|concluded|has been|have been|finished|now open|resumed|reopened|re-opened|resumes|reopens)\b")
SWAP = re.compile(r"swap|migrat|merge|rebrand|redenominat|ticker|rename|name change|conversion|splitting|consolidation")
BAD = re.compile(r"campaign|reward|competition|giveaway|airdrop|stock|wallet maintenance|prize|learn|earn|quiz")
_STOP = ("BTC ETH BNB USDT USDC BUSD TUSD DAI USDP PAX FDUSD USD1 USDE FRAX USTC UST ERC20 BEP20 BEP2 TRC20 EVM TRON BSC OKX MAINNET NFT DEX TOKEN SWAP "
         "THE AND NEW WBTC WETH AEUR EURI EUR XUSD RLUSD U")
STOP = set(_STOP.split())


def kind(title: str) -> str | None:
    """A: a swap, migration or rename is done. B: a coin's new network is done. The review's own words (ev1.py)."""
    x = title.lower()
    network = "integrat" in x and "deposit" in x and "complet" in x
    if BAD.search(x) or not (network or (DONE.search(x) and SWAP.search(x))):
        return None
    return "B" if network else "A"


def perps(title: str, what: str, known: dict[str, list[str]]) -> list[tuple[str, str]]:
    """The perps a title speaks of (ev2map.py). When a coin changes its ticker, only the new one."""
    text = re.sub(r" on .*?(Network|Chain|,|$)", " ", title) if what == "B" else title  # "on X (TICKER) Network" names the network, not the coin
    words = [y for x in re.findall(r"\(([^()]+)\)", text) for y in re.split(r"[\s,/&]+", x.strip())]
    if m := re.search(r"from\s+(\S+)(?:\s+\([^)]*\))?\s+to\s+([A-Z0-9]{2,})", title):
        words = [m[1], m[2], *words]
    words = words or re.findall(r"\b[A-Z][A-Z0-9]{1,9}\b", title)
    hits = list(dict.fromkeys(hit for w in words if w and w not in STOP and (hit := en.find(w, known))))
    return hits[-1:] if what == "A" and re.search(r"\bto\b|\binto\b", title) else hits


# ── the coin and the market at an entry ──
def facts(ven: str, sym: str, hour: int) -> dict[str, Any]:
    """The coin's 24-hour move (None for a younger perp), daily volatility over 30 days (None under 10 days), and whether it trades."""
    rows = uf.hours(ven, sym, hour - 720, 721)
    if hour not in rows:
        raise RuntimeError(f"{sym}: no bar of this hour")
    o = np.array([rows[h][0] for h in range(hour - 720, hour + 1, 24) if h in rows])
    return {"move": rows[hour][0] / rows[hour - 24][0] - 1 if hour - 24 in rows else None,
            "vol": float(np.diff(np.log(o)).std(ddof=1)) if len(o) >= 10 else None,
            "trades": sum(rows[h][1] for h in (hour - 1, hour) if h in rows) > 0}


def market(hour: int) -> tuple[float, list[str]]:
    """What the average coin did in 24 hours, and the coins by dollars traded in 7 days without BTC and ETH."""
    def one(s: str) -> dict[int, tuple[float, float]]:
        with binance_budget.bulk():  # waits for room: other books read at the same minute
            return uf.hours("binance", s, hour - 168, 169)

    syms = fb.coins()
    got = {s: r for s, r in fb._many(one, syms).items() if hour in r}
    if len(got) < 0.9 * len(syms):
        raise RuntimeError(f"average coin: {len(got)} of {len(syms)} coins answered")
    moves = [r[hour][0] / r[hour - 24][0] - 1 for r in got.values() if hour - 24 in r]
    traded = {s: sum(q for h, (_, q) in r.items() if h < hour) for s, r in got.items() if not uf.NOT_ALTS.match(s)}
    return sum(moves) / len(moves), sorted(traded, key=lambda s: -traded[s])[:16]


# ── the account ──
def enter(L: dict[str, Any], hour: int, now: float) -> None:
    """Read the three lists and open what is new, and what a sleeping Mac or a failed read held up for less than a day."""
    five, failed, new = picks(now), [], []
    for ven in ("binance", "kucoin", "okx"):
        try:
            rows = notices(ven, min(now, L["read"].get(ven, now)) - (LATE + 2) * HOUR, now)
        except Exception as e:  # noqa: BLE001 - one list that does not answer must not hold up the others; it is read again
            failed.append(f"{ven} notices: {type(e).__name__} {str(e)[:80]}")
            continue
        L["read"][ven] = now
        for t, title in rows:
            key, at = f"{ven}|{round(t)}|{title[:140]}", math.floor(t / HOUR) + 1
            if (what := kind(title)) and key not in L["done"] and at <= hour:
                new.append((at, t, key, ven, what, title[:140]))
    known = en.names() if new else {}
    for at, t, key, ven, what, title in sorted(new):
        row = {"coin": "", "kind": what, "event": t, "title": title, "by": ven}
        hits = perps(title, what, known)
        try:
            if hour - at > LATE:
                if at * HOUR > (L["since"] or now) and hits:
                    L["missed"].append(row | {"coin": ", ".join(s for _, s in hits), "why": f"over {LATE} hours late"})
            else:
                fresh = [hit for hit in hits if at - L["last_event"].get(hit[1], -GAP) >= GAP]
                seen = {hit: facts(*hit, hour) for hit in fresh}  # all that can fail is read before the first trade of a notice is booked
                live = any(f["trades"] for f in seen.values())
                average, busy = market(hour) if live else (0.0, [])
                px = uf.prices(L, more=any(v == "bybit" for v, _ in fresh)) if live else {}
                for hit in hits:
                    done = row | {"coin": hit[1], "symbol": hit[1]}
                    if hit not in seen:
                        done["result"] = "within 14 days of its last event"
                    elif not seen[hit]["trades"]:
                        done["result"] = "no trade in the last hour"
                    else:
                        f = {"run": seen[hit]["move"] - average if seen[hit]["move"] is not None else 0.0, "vol": seen[hit]["vol"]}
                        L["last_event"][hit[1]] = at
                        done |= f | {"result": trade(L, five, done, hit, f, px, busy, hour, now)}
                    L["events"].append(done)
                if not hits:
                    L["events"].append(row | {"result": "no perp"})
        except Exception as e:  # noqa: BLE001 - tried again until it is a day late
            failed.append(f"{title[:40]}: {type(e).__name__} {str(e)[:80]}")
            continue
        L["done"][key] = at
    L["done"] = {k: h for k, h in L["done"].items() if h > hour - 90 * 24}
    L["last_event"] = {k: h for k, h in L["last_event"].items() if h > hour - GAP}
    L["events"], L["missed"] = L["events"][-200:], L["missed"][-100:]
    if failed:
        raise RuntimeError("; ".join(failed)[:140])
    L["entered"] = hour


def trade(L: dict[str, Any], five: list[list[Any]], row: dict[str, Any], hit: tuple[str, str], f: dict[str, Any], px: dict[str, dict[str, float]],
          busy: list[str], hour: int, now: float) -> str:
    """One lot for each pair of hours and hedge among the settings that take the event."""
    ven, sym = hit
    if sym not in px[ven]:
        return "does not trade now"
    parts: dict[tuple[int, str], dict[str, float]] = {}
    for s in five:
        if not REOPEN.takes(s, f):
            continue
        name = json.dumps(s)
        want = min(REOPEN.top, REOPEN.base * 0.06 / f["vol"]) if s[3] == "vol" and f["vol"] else REOPEN.base
        w = min(want, 1 - sum(p["settings"].get(name, 0.0) for p in L["lots"]))  # never more than 100% short, first come first served
        if w >= 0.01:
            parts.setdefault((s[1], s[2]), {})[name] = w
    for (hold, hedge), settings in parts.items():
        size = L["equity"] * sum(settings.values()) / len(five)
        legs = uf.hedge(hedge, size, px["binance"], [s for s in busy if s != sym][:15])
        # "alts", not "alt": upgrade_fade sets lots named "alt" back to equal parts every hour, this review held them still
        p = {"ven": ven, "sym": sym, "coin": row["coin"], "kind": row["kind"], "event": row["event"], "title": row["title"], "opened": now, "hour": hour,
             "late_h": round(now / HOUR - math.floor(row["event"] / HOUR) - 1, 2), "hold": hold, "hedge": "alts" if hedge == "alt" else hedge,
             "settings": settings, "size": size, "qty": -size / px[ven][sym], "entry": px[ven][sym], "price": px[ven][sym],
             "slip": (0.01 if cn.meme(sym) else 1e-3) + ALT_EXTRA * (hedge == "alt"), "legs": legs, "pnl": 0.0, "funding": 0.0, "cost": 0.0}
        L["lots"].append(p)
        uf.charge(L, p, uf.one_side(p))
    return f"short, {sum(sum(s.values()) for s in parts.values()) / len(five):.1%} of the account" if parts else "no setting takes it, or no room"


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call, once an hour: first the open trades, which need no notice, then the notices and new trades."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    hour = int((now - uf.SETTLE) // HOUR)
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        steps = (("look", "next_try", lambda x: x["hour"] is None or x["hour"] < hour),
                 ("enter", "next_enter", lambda x: x["hour"] == hour and x["entered"] != hour and not x["killed"]))
        if L["killed"] or not any(now >= L[wait] and due(L) for _, wait, due in steps) or bot.lid_closed():
            return
        for step, wait, due in steps:
            if now < L[wait] or not due(L):
                continue
            new = copy.deepcopy(L)
            try:
                if step == "look":
                    uf.look(REOPEN, new, hour, now)
                else:
                    enter(new, hour, now)
                new["errors"].pop(step, None)
                new[wait] = 0.0
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("%s: %s failed", RULE, step)
                if step == "look":  # what `enter` did for the notices that could be read stands
                    new = L
                new["errors"][step], new[wait] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
            L = new
            L["error"] = "; ".join(L["errors"].values()) or None
            L["positions"] = uf.held(L)
            if L["last"]:
                cr.record(L, now, -sum(p["qty"] * p["price"] for p in L["lots"]), len({p["sym"] for p in L["lots"]}))
            bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API: upgrade_fade.status without its list of hours ahead, for this rule has none: a notice trades at the next full hour."""
    return uf.status(REOPEN, TESTED, "MOONSHOT") | {"next": [], "unread": []}
