"""IDX listing board and special notations for every listed stock, from the exchange's own free public data.

    load(refresh=False)   {ticker: {"board": str | None, "notations": [letters]}}, from disk, fetched when stale
    flags(ticker)         plain sentences for one stock, [] when clean or unknown (never fetches)
    special(data=None)    tickers on the special monitoring board or carrying a distress notation

Sources (both plain GET, User-Agent "Edgewise", one second apart; checked 2026-11-26):
  - https://www.idx.id/primary/StockData/GetSecuritiesStock?start=0&length=9999&board=
        944 rows {Code, Name, ListingDate, Shares, ListingBoard}; ListingBoard is Utama, Pengembangan, Akselerasi,
        Ekonomi Baru or Pemantauan Khusus (the special monitoring board, full call auction). 129 KB.
        ListedCompany/GetCompanyProfiles (field PapanPencatatan, 870 KB) carries the same board for 953 rows;
        the lighter call is used.
  - https://www.idx.id/primary/ListedCompany/GetSpecialNotation
        {SearchCriteria, ResultCount, Results: [{Id, EmitenCode, Notation "L,Y", Remarks, Date, Description}]}, one row
        per stock that carries at least one notation, all rows in one answer (109 on 2026-11-25). Descriptions are
        in Indonesian; MEANING below is the English wording.
Cache: data/cache/stock/notations.json = {fetched, sources, notes, items}; one day (fetched on an earlier date is stale).

Limits found:
  - "P" (free float below the listing minimum) does not appear in the data yet: it applies from 30 Nov 2026 to the
    Acceleration board and from 30 Apr 2027 to the Main and Development boards. Notations E, D, A, S are still
    published; they are removed with effect 30 Nov 2026.
  - The two answers can disagree for a day: on 2026-11-26 BOSS carried X but its board was still Pengembangan.
  - 10 codes in the company list with an empty board (BOLD, DR, HD, IJEE, MPMF, POST, SMFP, XMGB, YU, ZP) are not in
    the securities list at all, so they are absent here (flags() returns []); MBMA has an empty ListingBoard (None).
  - Notation "Date" is the exchange's as-of date; a letter may lag the underlying event.
  - Both endpoints answered 200 to a plain request. If one is refused or fails, its part is left empty and the
    reason is written to the cache "notes"; there is no retry and no header change.
"""

from __future__ import annotations

import json
import time
import urllib.request
from datetime import date
from typing import Any

from edgewise.data.market import ROOT

CACHE_FILE = ROOT / "data" / "cache" / "stock" / "notations.json"
BASE = "https://www.idx.id/primary/"
BOARDS_URL = BASE + "StockData/GetSecuritiesStock?start=0&length=9999&board="
NOTATIONS_URL = BASE + "ListedCompany/GetSpecialNotation"
MONITORING = "Pemantauan Khusus"

MEANING: dict[str, str] = {
    "B": "a bankruptcy petition (or a petition to annul a composition) is on file, or the company is bankrupt.",
    "M": "a PKPU (debt-payment suspension) petition is on file.",
    "L": "the company filed its financial statements late: the latest one on file is for an old period.",
    "Y": "the company has not held its annual general meeting within 6 months of its financial year end.",
    "X": "the company is on the special monitoring board.",
    "F": "the company was given an OJK administrative sanction or written order for a minor capital-market breach.",
    "C": "a legal case with a material impact involves the company, a subsidiary, a director or a commissioner.",
    "N": "the company uses multiple-voting-share stock but is not on the New Economy board.",
    "I": "the company does not use multiple-voting-share stock but is on the New Economy board.",
    "P": ("free float is below the listing minimum (Rule I-A; I-V for the Acceleration board). Added 3 Aug 2026; "
          "applies from 30 Nov 2026 to the Acceleration board and 30 Apr 2027 to the Main and Development boards."),
    "E": "the latest financial statements show negative equity (being removed 30 Nov 2026).",
    "D": "the auditor issued a disclaimer of opinion (being removed 30 Nov 2026).",
    "A": "the auditor issued an adverse opinion (being removed 30 Nov 2026).",
    "S": "the latest financial statements show no operating revenue (being removed 30 Nov 2026).",
}
# every letter except the two multiple-voting-share ones is a warning about the company itself
DISTRESS = frozenset(MEANING) - {"N", "I"}


def _get(url: str) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": "Edgewise"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def parse(boards: dict | None, notes: dict | None) -> dict[str, dict]:
    """Merge the two answers (None = that source was unavailable) into {ticker: {board, notations}}."""
    out: dict[str, dict] = {}
    for r in (boards or {}).get("data") or []:
        code = str(r.get("Code") or "").strip().upper()
        if code:
            out[code] = {"board": (r.get("ListingBoard") or "").strip() or None, "notations": []}
    for r in (notes or {}).get("Results") or []:
        code = str(r.get("EmitenCode") or "").strip().upper()
        if code:
            letters = [x.strip().upper() for x in str(r.get("Notation") or "").split(",") if x.strip()]
            out.setdefault(code, {"board": None, "notations": []})["notations"] = letters
    return out


def _read() -> dict | None:
    try:
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def load(refresh: bool = False) -> dict[str, dict]:
    """The cached table, fetched when missing, from an earlier day, or refresh=True. {} when nothing is available."""
    old = _read()
    if old and not refresh and old.get("fetched") == date.today().isoformat():
        return old.get("items", {})
    got: dict[str, Any] = {}
    notes: list[str] = []
    for i, (name, url) in enumerate((("boards", BOARDS_URL), ("notations", NOTATIONS_URL))):
        if i:
            time.sleep(1.0)
        try:
            got[name] = _get(url)
        except Exception as e:  # noqa: BLE001 - refused or down: record it, do not retry
            got[name] = None
            notes.append(f"{name} unavailable ({type(e).__name__}: {str(e)[:80]}): {url}")
    if got["boards"] is None and got["notations"] is None:
        return (old or {}).get("items", {})
    if got["notations"] is None:
        notes.append("notations list empty: the notation endpoint could not be loaded")
    items = parse(got["boards"], got["notations"])
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps({
        "fetched": date.today().isoformat(), "sources": [BOARDS_URL, NOTATIONS_URL], "notes": notes, "items": items,
    }, ensure_ascii=False), encoding="utf-8")
    return items


def _table(data: dict | None) -> dict[str, dict]:
    if data is not None:
        return data
    old = _read()  # never the network: a screener or a page must not block
    return (old or {}).get("items", {})


def flags(ticker: str, data: dict | None = None) -> list[str]:
    """Plain sentences for one stock. [] when clean, unknown, or the cache is missing and data is None."""
    row = _table(data).get(ticker.split(":")[-1].strip().upper())
    if not row:
        return []
    on_board = row.get("board") == MONITORING
    out = ["On the exchange's special monitoring board: traded by call auction only."] if on_board else []
    for letter in row.get("notations") or []:
        if letter == "X" and on_board:
            continue
        out.append(f"Notation {letter}: {MEANING.get(letter, 'not described in Edgewise.')}")
    return out


def special(data: dict | None = None) -> set[str]:
    """Tickers on the special monitoring board or carrying any distress notation."""
    return {t for t, r in _table(data).items()
            if r.get("board") == MONITORING or DISTRESS & set(r.get("notations") or [])}
