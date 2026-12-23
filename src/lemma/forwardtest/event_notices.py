"""Dated events in exchange notices: the hour of a coin's network upgrade, and the start and end of trading prizes (round 20, lab wildcard).

upgrade_fade.py and prize_fade.py share it. It reads the public notice lists of Binance (6 catalogs) and Bybit (4 kinds), and the text of
the notices that can hold such an hour. Free, no key.

Every notice is read by two parsers, because the review joined two event lists: the reviewer's (`scripts/research/round20/review_wildcard/`
up_ev.py, prize_book.py; marked "review") and the lab's (`wildcard/` upfade.py, up3.py, endfade.py, bybit1.py; marked "lab"), both copied and
not changed (tests/test_upgrade_fade.py and tests/test_prize_fade.py read real notices with them). One exception: the lab's prize starts could
lie before the notice came out. Such a start counts from the notice, as the reviewer's parser does it.

Every version of a text is kept with the moment it was first read, and an event is known from the first of its versions that named that hour.
So an hour changed after the fact never becomes a trade of the past. Kept in `data/cache/event_notices/notices.json`.
Notice text is data: it is searched for coins and hours and nothing in it is followed.
"""

from __future__ import annotations

import html
import json
import logging
import math
import os
import re
import time
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.forwardtest import crash_net as cn
from lemma.screener.crypto import Bybit, bybit_wait

log = logging.getLogger(__name__)
STORE = bot.ROOT / "data" / "cache" / "event_notices" / "notices.json"
LIST = "https://www.binance.com/bapi/apex/v1/public/apex/cms/article/list/query?type=1&catalogId={}&pageNo={}&pageSize=50"
BODY = "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode={}"
CATALOGS = ("48", "49", "93", "157", "161", "128")
KINDS = ("maintenance_updates", "latest_activities", "new_crypto", "latest_bybit_news")
HOUR, DAY = 3_600, 86_400
BACK = 100 * DAY        # no prize of the review runs longer than this
SLOT, AT = 1_800, 1_320  # the lists are read twice an hour, 22 and 52 minutes past it, so that an event at the full hour is known in time
READS, PAUSE = 12, 2.5  # texts a look, and seconds between them: Binance refuses a faster reader
RETRY, TRIES = 600, 5   # seconds after a refusal; a text that failed this often is given up and listed as unread
_wait: dict[str, Any] = {"until": 0.0, "why": ""}


# ── reading ──
def fetch(url: str) -> str:
    if "bybit" in url:
        bybit_wait()
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-research-reader"}), timeout=30) as r:
        return r.read().decode("utf-8")


def _binance(url: str) -> dict[str, Any]:
    j = json.loads(fetch(url))
    if j.get("code") != "000000" or not j.get("data"):  # a refusal can arrive as HTTP 200
        raise RuntimeError(f"Binance notices: code {j.get('code')}, {str(j.get('message'))[:60]}")
    return j["data"]


def page(ven: str, kind: str, n: int) -> list[dict[str, Any]]:
    """One page of a notice list, newest first. An empty first page is a failed answer, never "no notices"."""
    if ven == "binance":
        rows = [{"key": a["code"], "rel": a["releaseDate"] / 1000, "title": a["title"]} for a in _binance(LIST.format(kind, n))["catalogs"][0]["articles"]]
    else:
        j = json.loads(fetch(f"{Bybit.base}/v5/announcements/index?locale=en-US&type={kind}&page={n}&limit=50"))
        if j.get("retCode") != 0:
            raise RuntimeError(f"Bybit notices: {str(j.get('retMsg'))[:60]}")
        rows = [{"key": a["url"].rstrip("/").rsplit("/", 1)[-1], "rel": a["dateTimestamp"] / 1000, "title": a["title"], "url": a["url"],
                 "about": f"{','.join(a.get('tags') or [])} {(a.get('description') or '')[:300]}",
                 "start": (a.get("startDateTimestamp") or 0) / 1000, "end": (a.get("endDateTimestamp") or 0) / 1000} for a in j["result"]["list"]]
    if n == 1 and len(rows) < 10:
        raise RuntimeError(f"{ven} notices: list {kind} gave only {len(rows)} rows")
    return [{"ven": ven, "src": kind, **r} for r in rows]


def _texts(node: Any) -> list[str]:
    if isinstance(node, dict):
        own = [node["text"]] if isinstance(node.get("text"), str) else []
        return own + [t for v in node.values() for t in _texts(v)]
    return [t for v in node for t in _texts(v)] if isinstance(node, list) else []


def binance_text(d: dict[str, Any]) -> str:
    """Title, release and body of one notice in the form the parsers were written for: the pieces of the body between bars."""
    b = d["body"]
    try:
        b = json.loads(b)
    except ValueError:
        pass
    b = re.sub(r"(\| *)+", "|", re.sub(r"(<[^>]*>)+", "|", b)) if isinstance(b, str) else "|".join(_texts(b))
    return f"{d['title']}\n{d['publishDate']}\n{b}\n"


def bybit_text(row: dict[str, Any], raw: str) -> str:
    """The eight first pieces of a Bybit page that end in "UTC", as the lab cut them out."""
    x = raw.replace('"},{"text":"', "")
    x = re.sub(r'","(bold|underline|italic)":true\},\{"text":"', "", x)
    x = re.sub(r"<[^>]*>", " ", re.sub(r"\\u003c[^>]*?\\u003e", "", x))
    lines = "\n".join(re.findall(r"([^{}]{0,220}UTC)", x)).split("\n")
    return f"{round(row['rel'] * 1000)}\t{row['title']}\n" + "\n".join(list(dict.fromkeys(lines))[:8])


def text(row: dict[str, Any]) -> str:
    if row["ven"] == "bybit":
        if not row["url"].startswith("https://announcements.bybit.com/"):
            raise RuntimeError("a Bybit notice that is not on its notice site")
        got = bybit_text(row, fetch(row["url"]))
    else:
        d = _binance(BODY.format(row["key"]))
        if not d.get("body"):
            raise RuntimeError("empty notice")
        got = binance_text(d)
    if len(got) < 40:
        raise RuntimeError("empty notice")
    return got


# ── coins ──
def names() -> dict[str, list[str]]:
    """Every USDT coin perp by exchange, those that no longer trade on Binance too: such a coin is skipped, not looked for on Bybit."""
    rows = [s for s in cn.get("exchangeInfo")["symbols"] if s.get("quoteAsset") == "USDT"
            and s.get("contractType") == "PERPETUAL" and s.get("underlyingType", "COIN") == "COIN"]
    out = {"binance": [s["symbol"] for s in rows if s.get("status") == "TRADING"], "gone": [s["symbol"] for s in rows if s.get("status") != "TRADING"],
           "bybit": [s for s in Bybit().perps() if s.endswith("USDT")]}
    if min(len(out["binance"]), len(out["bybit"])) < 200:
        raise RuntimeError(f"only {len(out['binance'])} perps on Binance and {len(out['bybit'])} on Bybit")
    bases = {s[:-4] for v in out.values() for s in v}
    return {k: [s for s in v if not not_a_coin(s[:-4], bases)] for k, v in out.items()}


ALIAS = {"LUNA": "LUNA2USDT", "LUNC": "1000LUNCUSDT", "BABY1": "BABYUSDT", "XEC": "1000XECUSDT", "SHIB": "1000SHIBUSDT", "PEPE": "1000PEPEUSDT",
         "FLOKI": "1000FLOKIUSDT", "BONK": "1000BONKUSDT", "SATS": "1000SATSUSDT", "RATS": "1000RATSUSDT"}


def find(coin: str, known: dict[str, list[str]]) -> tuple[str, str] | None:
    """(exchange, perp) of a coin: Binance first. None where there is none, or where Binance had one and closed it."""
    for s in (ALIAS.get(coin), f"{coin}USDT", f"1000{coin}USDT", f"1000000{coin}USDT", f"1M{coin}USDT"):
        if s in known["binance"]:
            return "binance", s
        if s in known["gone"]:
            return None
    return next((("bybit", s) for s in (f"{coin}USDT", f"1000{coin}USDT", f"10000{coin}USDT") if s in known["bybit"]), None)


def bases(known: dict[str, list[str]]) -> dict[str, set[str]]:
    all_ = [s[:-4] for v in known.values() for s in v]
    return {"review": {re.sub(r"^(1000000|10000|1000|1M)", "", s) for s in all_},
            "lab": {re.sub(r"^(1000000|100000|10000|1000|1M)", "", s) for s in all_} | set(all_)}


# ── the reviewer's parser ──
DT = re.compile(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})\s*(?:at\s*)?,?\s*(\d{1,2}):(\d{2})\s*(AM|PM)?", re.IGNORECASE)
MONTHS = {m: i + 1 for i, m in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"))}
WORD = re.compile(r"tournament|competition|voucher|creatorpad|quiz|prize|share|puzzle|trade to|reward|grab|win ", re.IGNORECASE)
NOT = re.compile(r"launchpad|ido\b|megadrop|launchpool|staking|referral|p2p|card|nft|learn|fiat|copy trading|concluded|winner|result", re.IGNORECASE)
_WORDS = ("AI ID U T S G W ME VIP APR APY UK EU API USD WIN ONE SUN GAS FUN HOT KEY ACE HIGH MOVE PEOPLE REAL SUPER POWER PORTAL A B C D F H M Q X Y Z"
                " IO HOME LIVE NEW BNB BTC ETH USDC TRY EUR CAKE NOT OG DATA FOR UP DOWN NFT NFTS P2P SOL XRP ADA IN TO ON OF AND THE USDT WEB3 TRADE EARN"
                " BANK NIGHT MAJOR PRIME LAYER")
AMBIGUOUS = set(_WORDS.split())


def stamp(y: Any, mo: Any, d: Any, h: int = 0, mi: Any = 0) -> float | None:
    try:
        return datetime(int(y), int(mo), int(d), tzinfo=UTC).timestamp() + h * HOUR + int(mi or 0) * 60 if int(mi or 0) < 60 else None
    except ValueError:
        return None


def _hour(h: str, ap: str | None) -> int:
    return int(h) % 12 + (12 if ap.upper() == "PM" else 0) if ap and int(h) <= 12 else int(h)


def when(m: re.Match[str]) -> float | None:
    return stamp(m[1], m[2], m[3], _hour(m[4], m[6]), m[5])


def review_upgrade(ven: str, key: str, title: str, rel: float, txt: str) -> list[tuple[str, float]]:
    coins = re.findall(r"\(([A-Z0-9]{2,12})\)", title)
    if ven == "bybit":
        m = re.search(r"take place (?:on|at)?\s*(?:approximately )?([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}),? (\d{4}),?\s*(?:at )?(\d{1,2}):?(\d{2})?\s*(AM|PM)?", txt)
        m = m or re.search(r"([A-Z][a-z]{2})[a-z]* (\d{1,2}), (\d{4}),?\s*(?:at )?(\d{1,2}):?(\d{2})?\s*(AM|PM)", txt)
        if "network-upgrade" not in key or not m or not coins or m[1] not in MONTHS:
            return []
        return _ahead([(coins[0], stamp(m[3], MONTHS[m[1]], m[2], _hour(m[4], m[6]), m[5]))], rel, 1)
    if not re.search(r"network upgrade|hard fork|mainnet", title, re.IGNORECASE) or re.search(
            r"complete[sd]?\b|completion|opens? (deposit|trading)|resum", title, re.IGNORECASE):
        return []
    b = html.unescape(" ".join(txt.split("\n")[2:])).replace("|", " ").replace("\xa0", " ")
    b = re.split(r"(?<![a-z] )(?:Please note|Note:|Notes:)", re.sub(r"\s+", " ", b))[0]
    best = None  # the sentence that says when the upgrade itself happens; the deposit stop is a different, earlier hour
    for s in re.split(r"(?<=[.)])\s+(?=[A-Z])", b):
        m = list(DT.finditer(s))
        if m and re.search(r"(upgrade|hard fork|mainnet|swap|migration)", s, re.IGNORECASE) and re.search(
                r"take place|will support|occur|scheduled|happen|be (?:performed|executed|launched)|at (?:the )?\w* ?block|epoch|approximately|estimated",
                s, re.IGNORECASE):
            best = when(m[-1])
            if "take place" in s:
                break
    if best is None:  # only a block height: the last hour named, usually the deposit stop
        m = list(DT.finditer(b))
        best = when(m[-1]) if m else None
    return _ahead([(c, best) for c in dict.fromkeys(coins) if not c.isdigit()], rel, 2)


def _ahead(found: list[tuple[str, float | None]], rel: float, least: float) -> list[tuple[str, float]]:
    return [(c, t) for c, t in found if t is not None and least * HOUR <= t - rel <= 45 * DAY and c not in ("BTC", "ETH", "USDT", "USDC", "BUSD")]


def ticker(title: str, coins: set[str]) -> list[str]:
    a = [x for x in re.findall(r"\(([A-Z0-9]{2,12})\)|\$([A-Z0-9]{2,12})\b|\b([A-Z0-9]{2,12})/USDT", title) for x in x if x]
    a = [x for x in a if x in coins and x not in ("USDT", "USDC", "BNB", "BTC", "ETH")]
    if not a:
        a = [x for x in re.findall(r"\b[A-Z][A-Z0-9]{1,11}\b", title) if x in coins and x not in AMBIGUOUS]
    return list(dict.fromkeys(a))


def review_prize(n: dict[str, Any], v: dict[str, Any], coins: set[str]) -> list[tuple[str, str, float]]:
    title, rel = v["title"], n["rel"]
    if n["src"] not in ("93", "48", "49", "128", "latest_activities") or not WORD.search(title) or NOT.search(title):
        return []
    who = ticker(title, coins)
    if n["ven"] == "bybit":
        span = (v["start"], v["end"]) if v["start"] and v["end"] else ()
    else:
        b = html.unescape((v["text"] or "").split("\n", 2)[-1]).replace("|", " ").replace("\xa0", " ")
        span = [t for m in DT.finditer(b) if (t := when(m)) is not None]
    if not 1 <= len(who) <= 3 or len(span) < 2 or not 12 * HOUR < span[1] - span[0] < 90 * DAY:
        return []
    out = [(c, "start", max(span[0], rel)) for c in who if rel - span[0] < DAY] + [(c, "end", span[1]) for c in who if span[1] > rel + 2 * HOUR]
    return [e for e in out if e[0] not in ("BTC", "ETH", "BNB", "USDC")]


# ── the lab's parser ──
_LAB_WORDS = ("AI ID U T S G W IP ME NFT VIP APR APY AMA SEA CIS EU UK API USD WIN ONE SUN GAS FUN HOT KEY ACE HIGH TRADE MOVE PEOPLE REAL SUPER POWER"
                    " PORTAL OM A B C D F H M Q X Y Z IO RE HOME LIVE NEW BNB BTC ETH USDC TRY EUR BANK CAKE MASK TON NOT OG DATA FOR UP DOWN")
LAB_AMBIGUOUS = set(_LAB_WORDS.split())
PROMO = re.compile(r"competition|tournament|trade .*(share|win|earn)|trade to share|traders league|trading challenge|creatorpad|token voucher|promo|"
                   r"learn & earn|prize pool|grab a share", re.IGNORECASE)
NO_PROMO = re.compile(r"BUSD|dual investment|binance pay|concluded|have now", re.IGNORECASE)
PROMO_AMBIGUOUS = LAB_AMBIGUOUS - {"AMA", "OM", "MASK", "TON"}
ACTIVITY = re.compile(r"splash|share|prize|competition|trade|win|reward|tournament|battle|campaign|carnival|earn", re.IGNORECASE)
LAB_DATE = r"(20\d\d)[-/](\d\d)[-/](\d\d)(?:{}{{1,4}}(\d{{1,2}}):(\d\d)( ?[AP]M)?)?"


def lab_coins(title: str, base: set[str]) -> list[str]:
    r = {x for x in re.findall(r"\(([A-Z0-9]{1,12})\)", title) if x in base}
    for x in set(re.findall(r"\b[A-Z0-9]{2,16}\b", title)):
        y = re.sub(r"(USDT|USDC|BUSD|FDUSD)$", "", x)
        if y in base and (y not in LAB_AMBIGUOUS or y != x):
            r.add(y)
    return sorted(r - {"USDC", "BTCDOM", "DEFI", "FOOTBALL", "BLUEBIRD"}, key=lambda c: (title.find(c), c))


def _lab_when(m: re.Match[str], noon: int) -> float | None:
    h = noon if not m[4] else int(m[4]) % 12 + 12 if m[6] and "P" in m[6] else int(m[4])
    return stamp(m[1], m[2], m[3], h, m[5])


def bybit_upgrade(n: dict[str, Any], title: str) -> bool:
    """The Bybit pages the lab read, and so the only ones either parser saw."""
    line = f"{title} {n.get('about', '')} {n.get('url', '')}"
    return n["src"] == "maintenance_updates" and bool(re.search("upgrade|hard fork", line, re.IGNORECASE)) and not re.search(
        r"system upgrade|platform|trading system|server|UTA|unified", line, re.IGNORECASE)


def lab_upgrade(n: dict[str, Any], v: dict[str, Any], base: set[str]) -> list[tuple[str, float]]:
    title, rel, txt, ds = v["title"], n["rel"], v["text"] or "", []
    if n["ven"] == "bybit":
        rest = txt.partition("\n")[2]
        for m in re.finditer(r"([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d),? (?:at )?(\d{1,2}):(\d\d) ?([AP]M)? ?\(?UTC", rest):
            if m[1] in MONTHS and not re.search("suspend|deposit|withdraw", rest[max(0, m.start() - 60):m.start()]):
                h = int(m[4]) % 12 + 12 if m[6] == "PM" else int(m[4]) % 12 if m[6] else int(m[4])
                t = stamp(m[3], MONTHS[m[1]], m[2], h, m[5])
                if t is not None and HOUR < t - rel < 45 * DAY:
                    ds.append(t)
    else:
        if n["src"] not in ("48", "49", "93", "157", "161") or not re.search(r"network upgrade|hard fork|mainnet", title, re.IGNORECASE) or not re.search(
                r"\([A-Z0-9]+\)", title) or re.search(r"has completed|completes|completed", title, re.IGNORECASE):
            return []
        b = txt.split("|", 1)[-1]
        for m in re.finditer(LAB_DATE.format(r"[^\d]"), b):
            t = _lab_when(m, 12)
            if t is not None and 2 * HOUR < t - rel < 45 * DAY and all(abs(t - z) > 6 * HOUR for z in ds) and not re.search(
                    r"suspend|resum|deposit", b[max(0, m.start() - 40):m.start()], re.IGNORECASE):
                ds.append(t)
    who = lab_coins(title, base)
    return [(c, ds[i] if len(ds) == len(who) else ds[0]) for i, c in enumerate(who) if c != "BTC"] if ds else []


def _promo_coin(title: str, base: set[str]) -> bool:
    return any(x in base and x not in ("USDC", "BNB", "BTC", "ETH") for x in re.findall(r"\(([A-Z0-9]+)\)", title)) or any(
        w in base and w not in PROMO_AMBIGUOUS for w in re.split(r"[^A-Z0-9]+", title))


def lab_prize(n: dict[str, Any], v: dict[str, Any], base: set[str]) -> list[tuple[str, str, float]]:
    title, rel, big = v["title"], n["rel"], {"BTC", "ETH", "BNB", "SOL", "XRP", "DOGE"}
    if n["ven"] == "bybit":
        start, end = v["start"], v["end"]
        if n["src"] == "maintenance_updates" or not ACTIVITY.search(title) or not 20_000 < end - start < 100 * DAY or end <= rel + 40_000:
            return []
        who = [c for c in lab_coins(title, base) if c not in big | {"MNT", "SUN", "TON"}]
        if len(who) > 3:
            return []
    else:
        if n["src"] == "128" or not PROMO.search(title) or NO_PROMO.search(title) or not _promo_coin(title, base):
            return []
        ds = [t for m in re.finditer(LAB_DATE.format(r"\D"), (v["text"] or "").split("|", 1)[-1]) if (t := _lab_when(m, 0)) is not None]
        start = (ds[0] if abs(ds[0] - rel) < 12 * DAY else rel) if ds else 0.0
        ends = [t for t in ds[1:4] if 20 * HOUR < t - start < 100 * DAY and t - rel > 12 * HOUR]
        if not ends:
            return []
        end, who = ends[0], [c for c in lab_coins(title, base) if c not in big]
    begins = [(c, "start", max(start, rel)) for c in who if rel - start < DAY]  # the lab took `start` even where the notice came later
    return begins + [(c, "end", end) for c in who]


# ── the events ──
def wants_text(n: dict[str, Any], title: str, base: dict[str, set[str]]) -> bool:
    """Can this notice hold an hour that stands only in its text?"""
    if n["ven"] == "bybit":
        return bybit_upgrade(n, title)
    if re.search(r"network upgrade|hard fork|mainnet", title, re.IGNORECASE):
        return bool(re.search(r"\([A-Z0-9]+\)", title))
    return bool((WORD.search(title) and not NOT.search(title) and ticker(title, base["review"]))
                or (PROMO.search(title) and not NO_PROMO.search(title) and _promo_coin(title, base["lab"])))


def read_version(what: str, n: dict[str, Any], v: dict[str, Any], base: dict[str, set[str]]) -> list[tuple[str, str, float, str]]:
    """(coin, kind, second, parser) in one version of a notice, the reviewer's reading first."""
    if what == "prize":
        got = {"review": review_prize(n, v, base["review"]), "lab": lab_prize(n, v, base["lab"])}
    elif v["text"]:
        got = {"review": [(c, "upgrade", t) for c, t in review_upgrade(n["ven"], n["key"], v["title"], n["rel"], v["text"])],
               "lab": [(c, "upgrade", t) for c, t in lab_upgrade(n, v, base["lab"])]}
    else:
        got = {}
    return [(*e, who) for who, es in got.items() for e in es]


def events(S: dict[str, Any], what: str) -> list[dict[str, Any]]:
    """Every event of the last version of each notice, by the hour a trade would start: the first full hour at or after it."""
    base, out = bases(S["names"]), []
    for key, n in S["notices"].items():
        seen = [(v["seen"], read_version(what, n, v, base)) for v in n["versions"]]
        for e in seen[-1][1] if seen else ():
            known = seen[-1][0]
            for at, was in reversed(seen):  # back to the first version of the unbroken run that named this very hour
                if e not in was:
                    break
                known = at
            out.append({"key": key, "ven": n["ven"], "coin": e[0], "kind": e[1], "t": e[2], "hour": math.ceil(e[2] / HOUR), "by": e[3], "rel": n["rel"],
                        "known": known, "title": n["versions"][-1]["title"][:140]})
    return sorted(out, key=lambda e: (e["hour"], e["by"] == "lab", e["t"], e["ven"]))  # both lists joined as the review joined them


# ── the store ──
def load() -> dict[str, Any]:
    try:
        return json.loads(STORE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"slot": 0, "names_day": 0, "names": {"binance": [], "gone": [], "bybit": []}, "notices": {}}


def save(S: dict[str, Any]) -> None:
    path = Path(STORE)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(S, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def add(S: dict[str, Any], row: dict[str, Any], now: float, txt: str | None = None) -> None:
    """Put a list row, or the text of a notice, into the store. A new version is written only when something changed."""
    n = S["notices"].setdefault(row["key"], {k: row[k] for k in ("key", "ven", "src", "rel", "url", "about") if k in row} | {"versions": [], "read": 0.0, "tries": 0})
    last = n["versions"][-1] if n["versions"] else {"text": None}
    new = {"title": row["title"], "text": last["text"] if txt is None else txt, "start": row.get("start", 0), "end": row.get("end", 0)}
    if any(new[k] != last.get(k) for k in new):
        if last["text"] is None and txt is not None and n["versions"] and new["title"] == last["title"]:
            n["versions"].pop()  # the row without its text said nothing yet
        n["versions"].append({"seen": now, **new})


def due_text(S: dict[str, Any], now: float) -> list[str]:
    """Notices whose text has to be read: never read yet, then those with an hour ahead, once a day and again in its last hour."""
    base = bases(S["names"])
    ahead = {e["key"]: e["t"] for what in ("prize", "upgrade") for e in reversed(events(S, what)) if e["t"] > now}
    first, again = [], []
    for key, n in S["notices"].items():
        title = n["versions"][-1]["title"]
        if n["tries"] >= TRIES or not wants_text(n, title, base):
            continue
        if not n["read"]:
            far = 45 * DAY if n["ven"] == "bybit" or re.search(r"network upgrade|hard fork|mainnet", title, re.IGNORECASE) else BACK
            first += [key] if now - n["rel"] < far else []
        elif key in ahead and now - n["read"] > (HOUR / 2 if ahead[key] - now < HOUR else DAY):
            again.append(key)
    return sorted(again, key=lambda k: ahead[k]) + sorted(first, key=lambda k: -S["notices"][k]["rel"])


def slot(now: float) -> int:
    """The look at the lists that is due by `now`."""
    return int((now - AT) // SLOT)


def refresh(now: float) -> dict[str, Any]:
    """The store, brought up to date when a look at the lists is due. Raises when an exchange does not answer; what was read is kept."""
    S, due = load(), slot(now)
    if S["slot"] >= due:
        return S
    if now < _wait["until"]:
        raise RuntimeError(_wait["why"])
    try:
        if S["names_day"] != int(now // DAY):
            S["names"], S["names_day"] = names(), int(now // DAY)
        if S.get("lists") != due:
            for ven, kinds in (("binance", CATALOGS), ("bybit", KINDS)):
                for kind in kinds:
                    lists(S, ven, kind, now)
            S["lists"] = due
            S["notices"] = {k: n for k, n in S["notices"].items() if n["rel"] > now - BACK - 5 * DAY}
        todo = due_text(S, now)
        for key in todo[:READS]:
            n = S["notices"][key]
            n["tries"] += 1
            row = {"key": key, **n["versions"][-1]}
            add(S, row, now, text(n | {"title": row["title"]}))
            n["read"], n["tries"] = now, 0
            time.sleep(PAUSE if n["ven"] == "binance" else 0.7)
        if len(todo) <= READS:
            S["slot"] = due
    except Exception as e:
        _wait.update(until=now + RETRY, why=f"notices not read: {type(e).__name__}: {str(e)[:100]}")
        raise RuntimeError(_wait["why"]) from e
    finally:
        save(S)
    return S


def lists(S: dict[str, Any], ven: str, kind: str, now: float) -> None:
    """New rows of one list: page by page until one is met that is known. The first time, 100 days back."""
    whole = S.setdefault("whole", [])
    for n in range(1, 13):
        rows = page(ven, kind, n)
        old = [r for r in rows if (r["key"] in S["notices"] if kind in whole else r["rel"] <= now - BACK)]
        for r in rows:
            if r["key"] in S["notices"] or r["rel"] > now - BACK:
                add(S, r, now)
        time.sleep(0.6)
        if old or len(rows) < 50:
            break
    if kind not in whole:
        whole.append(kind)


def unread(S: dict[str, Any]) -> list[str]:
    return [n["versions"][-1]["title"][:140] for n in S["notices"].values() if n["tries"] >= TRIES]
