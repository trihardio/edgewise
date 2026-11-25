"""Free news for the News screen and the bots (feeds in config/news.yaml).

feed(group)    latest headlines for us | idx | crypto | macro (forex and commodities), newest first, tagged with the watchlist names they mention
search(symbol) headlines about one ticker or coin: Google News RSS plus matches from the group feeds
label(items)   every headline gets `labels` (Earnings, Hack, Listing, …) and `important`, from the regex rules under
               `importance:` in config/news.yaml

Headlines are fetched and parsed here; no model reads them, so the News screen costs no Claude tokens. Each group is
cached for `refresh_seconds` (60 s) however many screens ask; a feed that fails is skipped and reported, never fatal.
"""

from __future__ import annotations

import contextlib
import email.utils
import functools
import hashlib
import html
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "config" / "news.yaml"
GROUPS = ("us", "idx", "crypto", "macro")
MACRO_PREFIXES = {"FX", "TVC", "COMEX", "NYMEX", "CBOT", "ICE", "OANDA", "FOREXCOM"}
# a desktop browser's UA: several publishers refuse urllib's default one
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124 Safari/537.36", "Accept": "application/rss+xml, application/xml, text/xml, */*"}
ATOM = "{http://www.w3.org/2005/Atom}"
DC = "{http://purl.org/dc/elements/1.1/}"
SEARCH_TTL = 300
_cache: dict[Any, tuple[float, Any]] = {}
_lock = threading.Lock()


def config() -> dict[str, Any]:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8")) or {}


_refreshing: set[Any] = set()


def _cached(key: Any, ttl: float, fn: Any) -> Any:
    """TTL cache, stale-while-revalidate: past the TTL the last value is returned at once and one background thread
    refreshes it, so a slow feed (Nasdaq takes ~3 s) never makes a screen wait. Only the very first call waits."""
    with _lock:
        hit = _cache.get(key)
        if hit and time.monotonic() - hit[0] < ttl:
            return hit[1]
        if hit and key not in _refreshing:
            _refreshing.add(key)

            def refresh() -> None:
                try:
                    value = fn()
                    with _lock:
                        _cache[key] = (time.monotonic(), value)
                finally:
                    with _lock:
                        _refreshing.discard(key)

            threading.Thread(target=refresh, daemon=True).start()
        if hit:
            return hit[1]
    value = fn()
    with _lock:
        _cache[key] = (time.monotonic(), value)
    return value


def _get(url: str, timeout: float = 10) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:  # URLs come from config/news.yaml
        return r.read(2_000_000)


# ── parsing ──────────────────────────────────────────────────
def _text(s: str | None, limit: int) -> str:
    """HTML or entity-laden feed text -> one plain line."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= limit else s[: limit - 1].rsplit(" ", 1)[0] + "…"


def _when(s: str | None) -> int | None:
    """RFC 822 (RSS) or ISO 8601 (Atom) -> unix seconds; a date over an hour ahead is a feed error, so None."""
    if not s:
        return None
    try:
        t = email.utils.parsedate_to_datetime(s.strip()).timestamp()
    except (TypeError, ValueError):
        try:
            t = datetime.fromisoformat(s.strip()).timestamp()
        except ValueError:
            return None
    return int(t) if t <= time.time() + 3600 else None


def _item(title: str, url: str, source: str, published: int | None, summary: str = "") -> dict[str, Any]:
    return {"id": hashlib.sha1(url.encode()).hexdigest()[:12], "title": _text(title, 300), "url": url,
            "source": source, "published": published, "summary": _text(summary, 280), "tags": [], "labels": [],
            "important": False}


def parse_rss(body: bytes, source: str) -> list[dict[str, Any]]:
    """RSS 2.0 <item> or Atom <entry>. Items without a title or an http(s) link are dropped."""
    root = ET.fromstring(body)  # ElementTree resolves no external entities
    out = []
    for it in root.iter("item"):
        url = (it.findtext("link") or "").strip()
        when = it.findtext("pubDate") or it.findtext(f"{DC}date")
        out.append(_item(it.findtext("title") or "", url, source, _when(when), it.findtext("description") or ""))
    for e in root.iter(f"{ATOM}entry"):
        link = next((lk.get("href") for lk in e.iter(f"{ATOM}link") if lk.get("rel") in (None, "alternate")), "")
        when = e.findtext(f"{ATOM}published") or e.findtext(f"{ATOM}updated")
        out.append(_item(e.findtext(f"{ATOM}title") or "", link or "", source, _when(when), e.findtext(f"{ATOM}summary") or ""))
    return [i for i in out if i["title"] and i["url"].startswith(("http://", "https://"))]


def parse_binance(body: bytes, source: str) -> list[dict[str, Any]]:
    """Binance's announcement list (new listings), JSON."""
    data = json.loads(body)
    arts = ((data.get("data") or {}).get("catalogs") or [{}])[0].get("articles") or []
    return [_item(a["title"], f"https://www.binance.com/en/support/announcement/{a['code']}", source,
                  int(a["releaseDate"] / 1000) if a.get("releaseDate") else None)
            for a in arts if a.get("title") and a.get("code")]


def _pull(f: dict[str, str]) -> tuple[list[dict[str, Any]], str | None]:
    for attempt in (1, 2):
        try:
            body = _get(f["url"])
            return (parse_binance if f.get("kind") == "binance" else parse_rss)(body, f["name"]), None
        except urllib.error.HTTPError as e:  # the site answered "no" (429, 403…): asking again at once won't help
            return [], f"{type(e).__name__}: {str(e)[:120]}"
        except (urllib.error.URLError, TimeoutError, OSError) as e:  # a network blip (DNS flapped, 2026-11-25): one retry
            if attempt == 2:
                return [], f"{type(e).__name__}: {str(e)[:120]}"
            time.sleep(1.5)
        except Exception as e:  # noqa: BLE001  a parse failure: skip this feed, say why
            return [], f"{type(e).__name__}: {str(e)[:120]}"
    return [], "unreachable"


# ── watchlist tags ───────────────────────────────────────────
_SUFFIX = re.compile(r"\b(PT|Tbk|Persero|Inc|Incorporated|Corporation|Corp|Co|Ltd|Limited|plc|Holdings?|Group|"
                     r"Company|Class [A-C]|ETF|Trust)\b\.?", re.IGNORECASE)


def _core(name: str) -> str:
    """'PT Bank Rakyat Indonesia (Persero) Tbk.' -> 'Bank Rakyat Indonesia'; 'NVIDIA Corporation' -> 'NVIDIA'."""
    core = _SUFFIX.sub(" ", name.replace("(", " ").replace(")", " "))
    return re.sub(r"\s+", " ", core).strip(" ,.&-")


def watch_terms(group: str) -> list[tuple[str, re.Pattern[str]]]:
    """(symbol, pattern) per watchlist name: the ticker or coin as a word, and the company or coin name."""
    wl = (yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8")) or {}).get("watchlists") or {}
    names: dict[str, str] = {}
    try:
        from edgewise.data import heatmap
        if group == "idx":
            names = {r["symbol"]: r["name"] for r in heatmap.load_universe("lq45")[0]}
        elif group == "us":
            names = {r["symbol"]: r["name"] for r in heatmap.load_universe("sp500")[0]}
        else:
            names = {b: (a or {}).get("name", "") for b, a in (heatmap._binance_assets() or {}).items()}
    except Exception:  # noqa: BLE001  names are a bonus; tickers still tag
        names = {}
    if group == "macro":  # forex and commodities: hand-written patterns under `watch:` in config/news.yaml
        return [(sym, re.compile(rx, re.IGNORECASE)) for sym, rx in (config().get("watch") or {}).items()]
    out = []
    for raw in wl.get(group) or []:
        raw = str(raw)
        if group == "crypto":
            venue, _, ticker = raw.rpartition(":")
            ticker = ticker.replace("/", "")
            symbol = f"{venue or 'BINANCE'}:{ticker}"
            key = re.sub(r"(USDT|USDC|USD)(\.P)?$", "", ticker.upper())
        else:
            key = raw.upper()
            symbol = f"{'IDX' if group == 'idx' else 'US'}:{key}"
        # the ticker in capitals only (BUMI, LINK, not "Bumi" or "link"); the company or coin name in any case
        pattern = r"(?<![\w$])" + re.escape(key) + r"(?!\w)"
        name = _core(names.get(key, ""))
        if len(name) >= 4 and name.upper() != key:
            pattern += r"|(?i:(?<!\w)" + re.escape(name) + r"(?!\w))"
        out.append((symbol, re.compile(pattern)))
    return out


def _tag(items: list[dict[str, Any]], terms: list[tuple[str, re.Pattern[str]]]) -> None:
    for it in items:
        it["tags"] = [s for s, rx in terms if rx.search(it["title"])]


# ── importance labels ───────────────────────────────────────
@functools.lru_cache(maxsize=4)
def _compile(rules_json: str) -> list[tuple[str, bool, re.Pattern[str]]]:
    return [(name, bool(r.get("important")), re.compile(r["match"], re.IGNORECASE))
            for name, r in json.loads(rules_json).items()]


def label(items: list[dict[str, Any]], rules: dict[str, Any] | None) -> None:
    """Set `labels` (every category that matches the headline, in config order) and `important` (any matched category is
    marked important). Keyword rules on the title only: a first pass, not a judgement of the story."""
    compiled = _compile(json.dumps(rules or {}))  # key keeps the config order, which is the label order
    for it in items:
        hit = [(n, imp) for n, imp, rx in compiled if rx.search(it["title"])]
        it["labels"] = [n for n, _ in hit]
        it["important"] = any(imp for _, imp in hit)


# ── public ───────────────────────────────────────────────────
def feed(group: str, limit: int = 60) -> dict[str, Any]:
    """Latest headlines for one group, newest first, deduplicated by link and by title."""
    cfg = config()
    if group not in (cfg.get("groups") or {}):
        raise ValueError(f"unknown news group '{group}'. Options: {', '.join(cfg.get('groups') or {})}")

    def build() -> dict[str, Any]:
        g = cfg["groups"][group]
        feeds = g.get("feeds") or []
        with ThreadPoolExecutor(max_workers=8) as ex:
            pulled = list(ex.map(_pull, feeds))
        items, seen = [], set()
        for got, _ in pulled:
            for it in got:
                key = re.sub(r"\W+", "", it["title"].lower())
                if it["id"] in seen or key in seen:
                    continue
                seen.update((it["id"], key))
                items.append(it)
        items.sort(key=lambda i: i["published"] or 0, reverse=True)
        with contextlib.suppress(Exception):  # a broken watchlist never hides the news
            _tag(items, watch_terms(group))
        label(items, cfg.get("importance"))
        return {"group": group, "name": g.get("name", group), "fetched_at": int(time.time()),
                "refresh_seconds": int(cfg.get("refresh_seconds", 60)),
                "sources": [{"name": f["name"], "count": len(got), "error": err} for f, (got, err) in zip(feeds, pulled)],
                "items": items}

    out = _cached(("feed", group), float(cfg.get("refresh_seconds", 60)), build)
    return {**out, "items": out["items"][:limit]}


def _same_story(items: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Greedy grouping of headlines that share most of their words (the digest's 0.45 overlap), so two outlets running one
    story count as two outlets."""
    groups: list[tuple[set[str], list[dict[str, Any]]]] = []
    for it in items:
        w = _words(it["title"])
        hit = next((g for g in groups if w and len(w & g[0]) / len(w | g[0]) >= 0.45), None)
        if hit is None:
            groups.append((w, [it]))
        else:
            hit[1].append(it)
    return [g[1] for g in groups]


def breaking(hours: int | None = None) -> dict[str, Any]:
    """Recent, high-impact, verified stories across all four groups, newest first (rules: `breaking:` in config/news.yaml).
    Verified = an official source, a trusted newsroom, or `min_outlets` outlets on the same story; rumour wording is dropped.
    Reads the feeds' own 60 s cache, so it adds no fetches. Raises RuntimeError when every source failed."""
    cfg = config()
    b = cfg.get("breaking") or {}
    hrs = int(hours or b.get("hours", 12))

    def build() -> dict[str, Any]:
        imp = cfg.get("importance") or {}
        rules = [(n, re.compile(imp[n]["match"], re.IGNORECASE)) for n in b.get("use", [])]
        rules += [(n, re.compile(rx, re.IGNORECASE)) for n, rx in (b.get("rules") or {}).items()]
        reject, veto = (re.compile(b[k], re.IGNORECASE) if b.get(k) else None for k in ("reject", "veto"))
        official, trusted = set(b.get("official", [])), set(b.get("trusted", []))
        need = int(b.get("min_outlets", 2))
        cutoff = time.time() - hrs * 3600
        feeds = {g: feed(g, 500) for g in GROUPS}
        sources = [{**s, "group": g} for g, f in feeds.items() for s in f["sources"]]
        if all(s["error"] for s in sources):
            raise RuntimeError("every news source failed, so breaking news cannot be checked: " + "; ".join(
                f"{s['name']}: {s['error']}" for s in sources[:4]))
        pool, seen = [], set()
        for g, f in feeds.items():
            for it in f["items"]:
                if it["published"] and it["published"] >= cutoff and it["url"].startswith(("http://", "https://")) \
                        and it["id"] not in seen:
                    seen.add(it["id"])
                    pool.append({**it, "group": g})
        pool.sort(key=lambda i: i["published"])  # oldest first: the story's first headline leads its group
        # a denial is worded differently from the story it denies, so it vetoes by shared words (2+, half of the shorter
        # headline), not by grouping
        denials = [_words(i["title"]) for i in pool if veto and veto.search(i["title"])]
        out = []
        for grp in _same_story(pool):
            if any(len(d & w) >= 2 and len(d & w) / min(len(d), len(w)) >= 0.5
                   for d in denials for w in (_words(i["title"]) for i in grp)):
                continue
            ok = [i for i in grp if not (reject and reject.search(i["title"]))]
            labels = [n for n, rx in rules if any(rx.search(i["title"]) for i in ok)]
            if not labels:
                continue
            outlets = list(dict.fromkeys(i["source"] for i in ok))
            basis = ("official" if official & set(outlets) else "trusted" if trusted & set(outlets)
                     else "corroborated" if len(outlets) >= need else None)
            if basis is None:
                continue
            lead = min(ok, key=lambda i: (i["source"] not in official, i["source"] not in trusted, i["published"]))
            out.append({"id": lead["id"], "title": lead["title"], "url": lead["url"], "source": lead["source"],
                        "published": ok[0]["published"], "labels": labels, "basis": basis, "outlets": outlets,
                        "markets": list(dict.fromkeys(i["group"] for i in ok)),
                        "tags": list(dict.fromkeys(t for i in ok for t in i["tags"]))})
        out.sort(key=lambda i: i["published"], reverse=True)
        return {"fetched_at": int(time.time()), "hours": hrs, "items": out[:50], "sources": sources}

    return _cached(("breaking", hrs), float(cfg.get("refresh_seconds", 60)), build)


def group_of(symbol: str) -> str:
    prefix = symbol.partition(":")[0].upper()
    from edgewise.data.market import CEX
    return ("idx" if prefix == "IDX" else "macro" if prefix in MACRO_PREFIXES else "crypto" if prefix in CEX else "us")


_SUFFIX = re.compile(r"\b(tbk|pt|persero|inc|corp|corporation|co|company|holdings?|group|ltd|plc|limited|sa|nv|ag|"
                     r"perpetual|token|coin)\b\.?|[(),.]", re.IGNORECASE)


def _core_name(symbol: str) -> str | None:
    """The company or coin name without legal suffixes, first two words ("Bumi Resources Tbk." -> "Bumi Resources")."""
    try:
        from edgewise.data import symbols as sy

        name = next((c["name"] for c in sy.catalog() if c["symbol"].upper() == symbol.upper()), "")
    except Exception:  # noqa: BLE001 (no name: fall back to the ticker alone)
        return None
    words = _SUFFIX.sub(" ", name).split()[:2]
    return " ".join(words) if words and len(" ".join(words)) >= 4 else None


_STOP = {"the", "and", "for", "with", "saham", "dan", "yang", "di", "ke", "dari", "ini", "untuk", "stock", "shares"}


def _words(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", title.lower()) if (len(w) >= 3 or w.isdigit()) and w not in _STOP}


def digest(items: list[dict[str, Any]], days: int) -> dict[str, Any]:
    """What the headlines say, without a model: the same story from many outlets becomes one, stories about this symbol
    rank before the rest, important before routine, wide coverage before narrow. `lines` is the short read."""
    own = [i for i in items if i.get("about", True)]
    stories: list[dict[str, Any]] = []
    for it in sorted(own, key=lambda i: i.get("published") or 0, reverse=True):
        w = _words(it["title"])
        hit = next((st for st in stories if w and len(w & st["_w"]) / len(w | st["_w"]) >= 0.45), None)
        if hit is None:
            hit = {"title": it["title"], "url": it.get("url"), "_w": w, "ids": [], "count": 0, "labels": [],
                   "important": False, "first": it.get("published"), "last": it.get("published")}
            stories.append(hit)
        hit["ids"].append(it.get("id") or it["title"])
        hit["count"] += 1
        hit["important"] |= bool(it.get("important"))
        hit["labels"] += [lab for lab in it.get("labels", []) if lab not in hit["labels"]]
        hit["first"] = min(filter(None, [hit["first"], it.get("published")]), default=None)
    stories.sort(key=lambda st: (not st["important"], -st["count"], -(st["last"] or 0)))
    labels: dict[str, int] = {}
    for i in own:
        for lab in i.get("labels", []):
            labels[lab] = labels.get(lab, 0) + 1
    weeks: dict[str, int] = {}
    for i in own:
        if i.get("published"):
            d = datetime.fromtimestamp(i["published"], UTC).date()
            wk = str(d - timedelta(days=d.weekday()))
            weeks[wk] = weeks.get(wk, 0) + 1
    busy = max(weeks.items(), key=lambda kv: kv[1]) if weeks else None
    imp = sum(1 for i in own if i.get("important"))
    lines = [f"{len(own)} headlines about it in the last {days} days, {imp} of them important"
             + (f" ({', '.join(f'{k} {v}' for k, v in sorted(labels.items(), key=lambda kv: -kv[1])[:4])})." if labels else ".")]
    if busy and len(weeks) > 1:
        lines.append(f"Busiest week: from {busy[0]}, {busy[1]} headlines.")
    if len(items) > len(own):
        lines.append(f"{len(items) - len(own)} more match the ticker's word but name neither it nor the company: "
                     "probably another company, left out of this summary.")
    top = [{k: v for k, v in st.items() if k != "_w"} for st in stories[:8]]
    return {"total": len(items), "about": len(own), "important": imp, "labels": labels, "stories": top, "lines": lines}


AI_TTL = 6 * 3600  # one Haiku call per symbol and range per 6 hours, however often the screen asks
AI_MAX_HEADLINES = 80
AI_SYSTEM = ("You summarise market news for a trader. Use only the headlines given: no outside facts, no invented numbers, "
             "no price targets of your own, no advice to buy or sell. Headlines may be Indonesian: write in English. "
             "Format: a line starting 'In short:' (one sentence), then 3 to 6 bullets ('- ') of what is happening, most "
             "important first, each with its date; then a line starting 'Watch:' naming the next dated event if a "
             "headline gives one, else what to watch. If headlines disagree, say so. At most 170 words.")
_ai_locks: dict[tuple[str, int], threading.Lock] = {}


def ai_summary(symbol: str, hours: int, refresh: bool = False) -> dict[str, Any]:
    """A short read of all the headlines about `symbol` in the range, written by Haiku from the titles only (important
    first, at most 80, other companies left out). Cached in memory and on disk for 6 hours."""
    key = (symbol.upper(), hours)
    path = ROOT / "data" / "cache" / "news_ai" / (re.sub(r"[^A-Za-z0-9._-]", "_", f"{key[0]}-{hours}") + ".json")
    with _lock:
        lock = _ai_locks.setdefault(key, threading.Lock())
    with lock:  # two screens asking at once cost one call
        if not refresh and path.exists():
            with contextlib.suppress(ValueError, OSError):
                old = json.loads(path.read_text(encoding="utf-8"))
                if time.time() - old["made_at"] < AI_TTL:
                    return {**old, "cached": True}
        items = [i for i in search(symbol, hours, 1000) if i.get("about", True)]
        if not items:
            return {"text": None, "headlines_used": 0, "made_at": int(time.time()), "cached": False, "model": None}
        pick = sorted(items, key=lambda i: (not i.get("important"), -(i.get("published") or 0)))[:AI_MAX_HEADLINES]
        pick.sort(key=lambda i: -(i.get("published") or 0))
        day = lambda t: datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d") if t else "undated"
        lines = [f"{day(i.get('published'))} · {'/'.join(i.get('labels') or []) or '-'} · {i['title']} ({i.get('source', '')})"
                 for i in pick]
        days = max(1, round(hours / 24))
        prompt = (f"{symbol}: {len(items)} headlines in the last {days} days; the {len(pick)} below are the important ones "
                  "first, then the newest. Summarise what is happening.\n\n" + "\n".join(lines))
        from edgewise.core import claude_cli

        out = claude_cli.ask(prompt, AI_SYSTEM)
        res = {"text": out["text"], "model": "haiku", "headlines_used": len(pick), "headlines_total": len(items),
               "made_at": int(time.time()), "cost_usd": out.get("cost_usd")}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(res), encoding="utf-8")
        return {**res, "cached": False}


PLAIN = {"User-Agent": "Edgewise", "Accept": "*/*"}  # for sources that answer a plainly named client (no disguise)
FILING = re.compile(r"UMA|unusual|suspen|penghentian|dividen|HMETD|right|tender|delisting|go private|akuisisi|merger|"
                    r"pailit|PKPU|laporan keuangan|RUPS|pengendali|private placement|PMTHMETD|stock split|reverse", re.IGNORECASE)


def _idx_filings(code: str, days: int) -> list[dict[str, Any]]:
    """The exchange's own announcements for one IDX company (www.idx.id, the public site; answers a plain request).
    They are filed under the ticker, so they are always about it. Times are Jakarta (UTC+7)."""
    end = datetime.now(UTC).date() + timedelta(days=1)
    url = "https://www.idx.id/primary/ListedCompany/GetAnnouncement?" + urllib.parse.urlencode(
        {"kodeEmiten": code, "emitenType": "*", "indexFrom": 0, "pageSize": 100, "lang": "id", "keyword": "",
         "dateFrom": (end - timedelta(days=days + 1)).strftime("%Y%m%d"), "dateTo": end.strftime("%Y%m%d")})
    replies: list[dict[str, Any]] = []
    for page in range(10):  # 100 per page and `indexFrom` is the page number (measured: INET filed 229 in a year)
        with urllib.request.urlopen(urllib.request.Request(url.replace("indexFrom=0", f"indexFrom={page}"), headers=PLAIN),
                                    timeout=15) as r:
            data = json.loads(r.read(4_000_000))
        replies += data.get("Replies") or []
        if len(replies) >= int(data.get("ResultCount") or 0) or not data.get("Replies"):
            break
    out = []
    for rep in replies:
        p = rep.get("pengumuman") or {}
        title = (p.get("PerihalPengumuman") or p.get("JudulPengumuman") or "").strip()
        when = p.get("TglPengumuman")
        if not title or not when:
            continue
        att = next(iter(rep.get("attachments") or []), {})
        link = str(att.get("FullSavePath") or "")
        if link and not link.lower().endswith(".pdf") and att.get("PDFFilename"):
            link = f"{link.rstrip('/')}/{att['PDFFilename']}"
        ts = int((datetime.fromisoformat(when) - timedelta(hours=7)).replace(tzinfo=UTC).timestamp())
        it = _item(f"{code}: {title}", link or "https://www.idx.id/id/perusahaan-tercatat/keterbukaan-informasi/", "IDX announcement", ts, "")
        it["id"] = hashlib.sha1(str(p.get("Id2") or title + when).encode()).hexdigest()[:12]  # unique even without a PDF
        it["filing"] = True
        out.append(it)
    return out


def search_report(symbol: str, hours: int = 72, limit: int = 20) -> dict[str, Any]:
    """`search` plus which sources answered: {"items", "sources": [{"name", "count", "error"}]}. Raises when every
    source failed, so a failure is never cached as "no news"."""
    group = group_of(symbol)
    ticker = symbol.partition(":")[2] or symbol
    key = re.sub(r"(USDT|USDC|USD)(\.P)?$", "", ticker.upper()) if group == "crypto" else ticker.upper()
    cfg = config()
    s = (cfg.get("search") or {}).get(group) or {}
    if group == "macro":  # "gold price" for COMEX:GC1!, "EUR/USD" for FX:EURUSD (config `queries:`, else split a 6-letter pair)
        sym = symbol.upper()
        words = (cfg.get("queries") or {}).get(sym) or (f"{ticker[:3]}/{ticker[3:]}" if len(ticker) == 6 and ticker.isalpha() else key)

    def build() -> dict[str, Any]:
        days = max(1, round(hours / 24))
        core = None if group == "macro" else _core_name(symbol)  # "Bumi Resources": tells BUMI from "Bumi Atsiri"
        word = s.get("words", "")
        # the ticker OR the company: "AAPL" alone misses most Apple news, "Apple" alone catches fruit and records
        base = f'"{words}"' if group == "macro" else (f'("{key}" OR "{core}") {word}' if core else f'"{key}" {word}').strip()
        if days <= 7:
            queries = [f"{base} when:{days}d"]
        else:  # one Google News query returns at most 100 headlines (measured: 90 days of BUMI reached back one month)
            end = datetime.now(UTC).date() + timedelta(days=1)
            queries = [f"{base} after:{end - timedelta(days=d + 7)} before:{end - timedelta(days=d)}" for d in range(0, days, 7)]
        lang = {"hl": s.get("hl", "en-US"), "gl": s.get("gl", "US"), "ceid": s.get("ceid", "US:en")}
        srcs = [("Google News", "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q, **lang})) for q in queries]
        bing = [words] if group == "macro" else [f"{key} {word}".strip()] + ([f'"{core}"'] if core else [])
        mkt = {"setlang": "id", "cc": "ID"} if group == "idx" else {"setlang": "en", "cc": "US"}
        srcs += [("Bing News", "https://www.bing.com/news/search?" + urllib.parse.urlencode({"q": q, "format": "rss", **mkt})) for q in bing]
        report: dict[str, list[Any]] = {}

        def grab(src: tuple[str, str]) -> list[dict[str, Any]]:
            got, err = _pull({"name": src[0], "url": src[1]})
            report.setdefault(src[0], []).append((len(got), err))
            return got

        with ThreadPoolExecutor(max_workers=3) as ex:  # gentle: 13 Google requests at once drew a rate limit (2026-11-25)
            found = [it for got in ex.map(grab, srcs) for it in got]
        for it in found:  # "Headline - Publisher": keep the headline, name the publisher
            head, sep, pub = it["title"].rpartition(" - ")
            if it["source"] in ("Google News", "Bing News") and sep and pub and len(pub) < 60:
                it["title"], it["source"] = head, f"{pub} ({it['source']})"
        if group == "idx":
            try:
                filings = _idx_filings(key, days)
                found += filings
                report["IDX announcements"] = [(len(filings), None)]
            except Exception as e:  # noqa: BLE001 (the exchange site down: the other sources still count)
                report["IDX announcements"] = [(0, f"{type(e).__name__}: {str(e)[:100]}")]
        rx = (dict(watch_terms("macro")).get(symbol.upper()) if group == "macro" else None) or re.compile(
            r"(?<![\w$])" + re.escape(key) + r"(?!\w)")  # the ticker or coin in capitals (macro: its watch pattern)
        named = re.compile(r"\b" + re.escape(core) + r"\b", re.IGNORECASE) if core else None
        found += [dict(i) for i in feed(group, limit=500)["items"] if rx.search(i["title"])]
        sources = [{"name": n, "count": sum(c for c, _ in r), "error": next((e for _, e in r if e), None)} for n, r in report.items()]
        if not found and sources and all(x["error"] for x in sources):
            raise RuntimeError("no news source answered: " + "; ".join(f"{x['name']}: {x['error']}" for x in sources))
        cutoff = time.time() - hours * 3600
        out, seen = [], set()
        for it in sorted(found, key=lambda i: i["published"] or 0, reverse=True):
            k = it["id"] if it.get("filing") else re.sub(r"\W+", "", it["title"].lower())  # monthly filings share titles
            if k in seen or (it["published"] or 0) < cutoff:
                continue
            seen.add(k)
            it["about"] = group == "macro" or it.get("filing", False) or bool(rx.search(it["title"]) or (named and named.search(it["title"])))
            out.append(it)
        label(out, cfg.get("importance"))
        for it in out:  # the exchange's own notices: always labelled, important when they move a stock
            if it.pop("filing", False):
                it["labels"] = ["Filing", *it["labels"]]
                it["important"] = it["important"] or bool(FILING.search(it["title"]))
        return {"items": out, "sources": sources}

    got = _cached(("search", key, group, hours), SEARCH_TTL if hours <= 2160 else 1800, build)  # a year back: 53 queries, keep 30 min
    return {"items": got["items"][:limit], "sources": got["sources"]}


def search(symbol: str, hours: int = 72, limit: int = 20) -> list[dict[str, Any]]:
    """Headlines about one symbol from the last `hours`, newest first, deduplicated by title: Google News (ticker or
    company name), Bing News, the exchange's announcements for IDX stocks, and the group feeds' matches."""
    return search_report(symbol, hours, limit)["items"]
