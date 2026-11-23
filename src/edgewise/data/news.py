"""Free news for the News screen and the bots (feeds in config/news.yaml).

feed(group)    latest headlines for us | idx | crypto, newest first, tagged with the watchlist names they mention
search(symbol) headlines about one ticker or coin: Google News RSS plus matches from the group feeds

Headlines are fetched and parsed here; no model reads them, so the News screen costs no Claude tokens. Each group is
cached for `refresh_seconds` (60 s) however many screens ask; a feed that fails is skipped and reported, never fatal.
"""

from __future__ import annotations

import contextlib
import email.utils
import hashlib
import html
import json
import re
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "config" / "news.yaml"
GROUPS = ("us", "idx", "crypto")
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
            "source": source, "published": published, "summary": _text(summary, 280), "tags": []}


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
    try:
        body = _get(f["url"])
        return (parse_binance if f.get("kind") == "binance" else parse_rss)(body, f["name"]), None
    except Exception as e:  # noqa: BLE001  any network or parse failure: skip this feed, say why
        return [], f"{type(e).__name__}: {str(e)[:120]}"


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
        return {"group": group, "name": g.get("name", group), "fetched_at": int(time.time()),
                "refresh_seconds": int(cfg.get("refresh_seconds", 60)),
                "sources": [{"name": f["name"], "count": len(got), "error": err} for f, (got, err) in zip(feeds, pulled)],
                "items": items}

    out = _cached(("feed", group), float(cfg.get("refresh_seconds", 60)), build)
    return {**out, "items": out["items"][:limit]}


def _group_of(symbol: str) -> str:
    prefix = symbol.partition(":")[0].upper()
    from edgewise.data.market import CEX
    return "idx" if prefix == "IDX" else "crypto" if prefix in CEX else "us"


def search(symbol: str, hours: int = 72, limit: int = 20) -> list[dict[str, Any]]:
    """Headlines about one symbol from the last `hours`: Google News RSS for its ticker or coin, plus the group feeds'
    matches. Newest first, deduplicated by title."""
    group = _group_of(symbol)
    ticker = symbol.partition(":")[2] or symbol
    key = re.sub(r"(USDT|USDC|USD)(\.P)?$", "", ticker.upper()) if group == "crypto" else ticker.upper()
    s = (config().get("search") or {}).get(group) or {}

    def build() -> list[dict[str, Any]]:
        q = f'"{key}" {s.get("words", "")} when:{max(1, hours // 24)}d'.strip()
        url = ("https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": q, "hl": s.get("hl", "en-US"), "gl": s.get("gl", "US"), "ceid": s.get("ceid", "US:en")}))
        found, _ = _pull({"name": "Google News", "url": url})
        for it in found:  # "Headline - Publisher": keep the headline, name the publisher
            head, sep, pub = it["title"].rpartition(" - ")
            if sep and pub:
                it["title"], it["source"] = head, f"{pub} (Google News)"
        rx = re.compile(r"(?<![\w$])" + re.escape(key) + r"(?!\w)")  # the ticker or coin in capitals
        found += [dict(i) for i in feed(group, limit=500)["items"] if rx.search(i["title"])]
        cutoff = time.time() - hours * 3600
        out, seen = [], set()
        for it in sorted(found, key=lambda i: i["published"] or 0, reverse=True):
            k = re.sub(r"\W+", "", it["title"].lower())
            if k in seen or (it["published"] or 0) < cutoff:
                continue
            seen.add(k)
            out.append(it)
        return out

    return _cached(("search", key, group, hours), SEARCH_TTL, build)[:limit]
