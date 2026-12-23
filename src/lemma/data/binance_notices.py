"""Binance delisting notices: which coins Binance said it will delist (spot or USDT-M perpetual), and when it said so.

Source: Binance's own announcement feed, the "Delisting" catalog (id 161, notices from 2022-02-17), read with a plain
client. The list gives each notice's title and time; the full text of a delisting notice is read once and kept in
data/cache/binance_announcements/<code>.json. Free and public; the endpoint is undocumented, so every answer is
checked (Binance's own status code and a non-empty body) and a refusal is never stored.

Used by the DSL function `delisting_notice()` (strategies/expr.py) for Crypto Delisting Notice Short. The parser is
the research one (scripts/research/crypto_round10/event_shorts/events.py `classify`, crypto round 10) without its
Monitoring Tag part: tags measured 0R there. What it leaves out, as the research did: BUSD and COIN-M contracts, index
perps, stablecoins and wrapped tokens, leveraged tokens, options, margin-only and pair-only removals, delistings that
serve a rebrand or token swap, postponements and the MINA technical suspension.
"""

from __future__ import annotations

import html
import json
import logging
import os
import re
import time
import urllib.request
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "data" / "cache" / "binance_announcements"
LIST = DIR / "delisting-list.json"
SEED = ROOT / "data" / "cache" / "news_events" / "binance_cat161.json"  # the whole catalog, saved by pump round 1
LIST_URL = ("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
            "?type=1&catalogId=161&pageNo=1&pageSize=50")
BODY_URL = "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode={}"
REFRESH = 60.0        # seconds between reads of the list
NEW_BODIES = 5        # notice texts read per refresh at most
NOT_COIN = {"USDS", "USDP", "IDRT", "SUSD", "RENBTC", "DOTECO", "FOOTBALL", "BLUEBIRD", "DEFI"}

WANTED = re.compile(r"Binance (Will )?Delists?\b|Vote to Delist Results|Futures Will Delist|Delisting of USD|"
                    r"Futures to Suspend Trading|Futures Will Discontinue Support for (?!.*Multi-Assets)", re.IGNORECASE)
# BUSD(?!T): a BUSD-margined contract (ANCBUSD), never a USDT one whose coin ends in B (PTBUSDT). The research parser
# skipped both kinds, and so missed two notices (2024-03-25 ANT, DGB, CTK; 2026-10-21 PTB, MITO).
SKIPPED = re.compile(r"COIN-M|Coin-Margined|BUSD(?!T)|Options|Leveraged Tokens|Margin Pairs$|ZAR Trading Pairs|"
                     r"Stablecoin Trading Pairs", re.IGNORECASE)
_TICKER = re.compile(r"^[A-Z0-9]{1,15}$")
_TIME = re.compile(r"(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) \(UTC\)")

_memo: dict[str, Any] = {"at": -1e18, "out": {}}


# ── reading ──────────────────────────────────────────────────
def _get(url: str) -> dict[str, Any]:
    """Binance's answer when its own status code says success. Raises otherwise: a refusal can arrive as HTTP 200."""
    req = urllib.request.Request(url, headers={"User-Agent": "edgewise/0.1"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.loads(r.read().decode("utf-8"))
    if j.get("code") != "000000" or not j.get("data"):
        raise ValueError(f"Binance announcements: code {j.get('code')}, {str(j.get('message'))[:80]}")
    return j["data"]


def _save(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, path)


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _walk(node: Any, out: list[str]) -> None:
    if isinstance(node, dict):
        if node.get("node") == "text":
            out.append(node.get("text", ""))
        if node.get("tag") in ("p", "li", "br", "tr", "h1", "h2", "h3", "h4"):
            out.append("\n")
        for child in node.get("child", []) or []:
            _walk(child, out)
    elif isinstance(node, list):
        for child in node:
            _walk(child, out)


def text_of(body: str) -> str:
    """A notice body as plain lines. New notices carry a JSON node tree, older ones HTML."""
    if body.lstrip().startswith("{"):
        parts: list[str] = []
        _walk(json.loads(body), parts)
        txt = "".join(parts)
    else:
        txt = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br\s*/?>|</(p|li|div|tr|h\d)>", "\n", body)))
    return "\n".join(ln.strip() for ln in txt.splitlines() if ln.strip())


# ── parsing ──────────────────────────────────────────────────
def _tickers(s: str) -> list[str]:
    par = re.findall(r"\(([A-Z0-9]{2,15})\)", s)
    if par:
        return par
    return [t for t in (x.strip() for x in re.split(r",|&|\band\b", s)) if _TICKER.match(t)]


def classify(title: str, text: str) -> list[tuple[str, str]]:
    """[("spot" | "perp", ticker or USDT contract)] for one notice; empty when it is not a coin delisting."""
    if re.search(r"Postponed", title) or re.search(r"Suspend Trading on USDT-Margined MINA", title):
        return []
    if re.search(r"FTT Margin Pairs, USDⓈ-M Futures", title):
        return [("perp", "FTTUSDT")]
    if re.search(r"Futures Will Delist", title):
        if re.search(r"COIN-M|Coin-Margined|BUSD(?!T)", title) or re.search(r"rebranding plan", text):
            return []
        out: list[str] = []
        for para in text.split("\n"):  # the settlement sentence: every contract named before each "at <time> (UTC)"
            if not re.search(r"settlement|delist", para, re.IGNORECASE) or "USDT" not in para:
                continue
            pos = 0
            for m in _TIME.finditer(para):
                seg = para[pos:m.start()]
                bare = [x + "USDT" for x in re.findall(r"\b([A-Z0-9]{2,20}) [Pp]erpetual", seg) if not x.endswith("USDT")]
                out += [c for c in re.findall(r"\b([A-Z0-9]{2,20}USDT)\b", seg) + bare if c not in out]
                pos = m.end()
            if out:
                break
        if not out:  # list format: "<date> <time> (UTC): USDⓈ-M XUSDT Perpetual Contract", first block only
            for rest in re.findall(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} \(UTC\):?\s*(.*)$", text.split("not allowed to open", 1)[0], re.MULTILINE):
                out += [c for c in re.findall(r"\b([A-Z0-9]{1,20}USDT)\b", rest) if c not in out]
        if not out:  # old titles: "Delist TLM and ICP USDT-Margined Contracts"
            for c in _tickers(re.sub(r"USDT-Margined|USDⓈ-M|Perpetual|Futures|Contracts?|Will Delist|Binance", " ", title)):
                c = c if c.endswith("USDT") else c + "USDT"
                if c not in out:
                    out.append(c)
        return [("perp", c) for c in out]
    if re.search(r"Rebranding|Margin Pairs and|Options|Leveraged|ZAR Trading|Stablecoin Trading", title):
        return []
    m = re.search(r"(?:Binance (?:Will )?Delists? |Vote to Delist Results and Will Delist )(.+?)"
                  r"(?: on \d{4}[-/]\d{2}[-/]\d{2}.*| Token)?$", title)
    if not m:
        return []
    rows = [("spot", tk) for tk in _tickers(m.group(1))]
    # a spot notice may also settle the coin's USDT-M perp; the coin is already listed above
    c = re.search(r"Futures will close all positions[^\n]*?settlement on (.+?) at \d{4}-\d{2}-\d{2} \d{2}:\d{2} \(UTC\)", text)
    if c:
        rows += [("perp", x) for x in re.findall(r"\b([A-Z0-9]{1,20}USDT)\b", c.group(1))]
    return rows


def coin(name: str) -> str:
    """The coin of a ticker or USDT contract: 1000PEPEUSDT and PEPE are both PEPE."""
    base = name.removesuffix("USDT") if name.endswith("USDT") and len(name) > 4 else name
    for prefix in ("1000000", "1000", "1M"):
        if base.startswith(prefix) and len(base) > len(prefix):
            return base.removeprefix(prefix)
    return base


# ── the notices ──────────────────────────────────────────────
def _articles(fetch: bool) -> list[dict[str, Any]]:
    """Every notice of the catalog known so far, by id: the saved list, the research seed, and the newest page."""
    known = {x["id"]: x for src in (_load(SEED), _load(LIST)) for x in src or []}
    if fetch:
        try:
            page = _get(LIST_URL)["catalogs"][0]["articles"]
            new = {x["id"]: x for x in page if x.get("code") and x.get("title") and x.get("releaseDate")}
            if new.keys() - known.keys() or not LIST.exists():
                _save(LIST, list((known | new).values()))
            known |= new
        except Exception as e:  # noqa: BLE001 - the feed is down or refused: the notices already known still stand
            log.warning("Binance delisting list not read: %s", str(e)[:120])
    return sorted(known.values(), key=lambda x: x["releaseDate"])


def _body(art: dict[str, Any], fetch: bool) -> dict[str, Any] | None:
    """{title, publishDate, body} of one notice, from disk or read once. None when it could not be read."""
    path = DIR / f"{art['code']}.json"
    d = (_load(path) or {}).get("data")
    if d is None and fetch:
        try:
            d = _get(BODY_URL.format(art["code"]))
            if not d.get("body") or str(d.get("title", "")).strip() != art["title"].strip():
                raise ValueError("empty body or another notice's title")
            _save(path, {"code": "000000", "data": d})
        except Exception as e:  # noqa: BLE001 - asked again at the next refresh
            log.warning("Binance notice %s not read: %s", art["code"], str(e)[:120])
            return None
    return d


def delistings(now: float | None = None, fetch: bool = True) -> dict[str, list[float]]:
    """{coin, or the USDT contract a futures notice names: [when Binance announced its delisting, UTC seconds, oldest
    first]}. A futures notice is kept by its contract, as BOBUSDT is not 1000000BOBUSDT (round 15 W3). The later of
    the list's time and the notice's own is used (they differ by up to 36 s). Kept for REFRESH seconds. A notice whose text cannot be read
    yet is left out until it can: no signal is safer than a guessed coin list."""
    clock = time.monotonic() if now is None else now
    if clock - _memo["at"] < REFRESH:
        return _memo["out"]
    out: dict[str, set[float]] = {}
    budget = NEW_BODIES
    for art in _articles(fetch):
        if not WANTED.search(art["title"]) or SKIPPED.search(art["title"]):
            continue
        on_disk = (DIR / f"{art['code']}.json").exists()
        d = _body(art, fetch and (on_disk or budget > 0))
        budget -= 0 if on_disk else 1
        if d is None:
            continue
        at = max(int(art["releaseDate"]), int(d.get("publishDate") or 0)) / 1000
        for kind, name in classify(art["title"], text_of(d["body"])):
            if coin(name) not in NOT_COIN and name.removesuffix("USDT") not in NOT_COIN:
                out.setdefault(name if kind == "perp" else coin(name), set()).add(at)
    _memo.update(at=clock, out={c: sorted(ts) for c, ts in out.items()})
    return _memo["out"]
