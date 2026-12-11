"""Company documents for one IDX or US stock, read by plain code (no AI, no tokens): the lines that matter for
fundamentals, marked by fixed rules, for the Research Analyst (the Brief's Stock analysis run) and the Desk's live view.

Where it reads (free, plain requests that name themselves, robots.txt obeyed, at most one request a second per site):
  - IDX: the company's own website, from its idx.id profile (Website field): the home page and up to 7 same-site pages
    whose link says about, business, products, news, investor (first) or reports (English or Indonesian); then what
    it filed at idx.id (GetFinancialReport): the LK of its latest quarter, its latest annual report and the LK of its
    latest audited year, every PDF of each filing (statements, cover letters, explanations, checklists), read with
    pypdfium2; then every PDF the website's pages link to, newest year first. A file listed twice is read once; one
    that repeats another is named and not shown twice. Each line keeps its PDF page. A read PDF is kept half a year;
    each filing has 90 s and the website's PDFs 120 s, and what a limit leaves is named (a later read goes on).
  - US: the latest 10-K on SEC EDGAR (its primary document), then the company website (EDGAR's profile, else Yahoo's).
Not read: scanned PDFs (no text layer; named, no OCR); the filings' xlsx and XBRL zips (their statements are also
in the filing as FinancialStatement-<year>-<period>-<CODE>.pdf, which is read).
A site that refuses a plain request is skipped and named; it is never retried with a browser disguise. SEC asks automated readers to name themselves: if EDGAR refuses,
set SEC_USER_AGENT in .env to "Name email@example.com".

The marks are words, not a verdict: a line counts when it names a term below and holds a figure (a percentage, an amount
with its currency or unit); a risk word, and a line saying what the company does (Business), count without one.
10-K risk factors repeat risk words in every filing. Measured 2026-12-04: BUMI 7 pages 45 marks, AYAM 8 pages 15
(its figures are in PDFs), BBRI 1 page 0 (no links in its home page), AAPL 10-K 118 marks. Annual reports 2025,
measured 2026-12-04: BUMI 514 PDF pages 532 marks, AYAM 272 pages 252, BBRI att1 870 pages 1590 and att2 537 pages
1110 (att4 repeats att2); about 13 s a stock with the website, a second once the PDFs are kept.

    read(symbol, stop)  yields each document as it is read: {url, title, source, lines, hits, found, tally}, or
                        {url, source, error}; saves data/cache/filings/<SYMBOL>.json at the end (replayed for 3 days)
    scan(text)          the pure rule pass: (lines, hits)
    summary(saved)      the compact form the CLI prints for a bot (`python -m edgewise company-docs IDX:BUMI`)
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.robotparser
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote, urldefrag, urljoin, urlparse

from edgewise.data.market import ROOT

CACHE = ROOT / "data" / "cache" / "filings"
TTL = 3 * 86_400
UA = "Edgewise/1.0 (personal research reader; one request a second)"
US = {"NASDAQ", "NYSE", "AMEX", "NYSEARCA", "NYSEAMERICAN", "ARCA", "BATS", "OTC"}
MAX_PAGES = 8  # a website: the home page and 7 more
SHOWN = 40  # marked lines a document sends to the view; every mark is counted in `found`
DEADLINE = 75.0  # seconds: no new web page starts after this
PDF_LIMIT = 80_000_000  # bytes: a bigger annual report part is skipped and named
PDF_BUDGET = 90.0  # seconds for one filing's PDFs (an annual report part is about 3 s to fetch and 1-3 s to read)
WEB_PDF_BUDGET = 120.0  # seconds for the PDFs the website links to
PDF_TTL = 180 * 86_400  # a filed PDF never changes at its address: read once, kept half a year

# (category, tone, counted without a figure, pattern); English and Indonesian, matched as whole words, any case
TERMS: list[tuple[str, str, bool, str]] = [
    ("Revenue", "", False, r"revenues?|net sales|total sales|pendapatan|penjualan(?: bersih)?"),
    ("Profit", "", False, (r"net (?:income|profit|loss)|operating (?:income|profit)|gross profit|ebitda|"
                           r"laba (?:bersih|usaha|kotor|tahun berjalan)|rugi bersih")),
    ("Margin", "", False, r"(?:gross|operating|net|ebitda) margins?|margins?|marjin"),
    ("Growth", "+", False, r"grew|growth|increased|record high|tumbuh|pertumbuhan|meningkat|naik|kenaikan"),
    ("Debt", "", False, r"debt|borrowings?|bank loans?|bonds?|notes due|leverage|utang|pinjaman|obligasi|sukuk"),
    ("Cash flow", "", False, r"free cash flow|operating cash flow|cash flows? from operat\w*|arus kas"),
    ("Dividend", "+", False, r"dividends?|dividen|buy ?backs?|share repurchases?|repurchased|pembelian kembali saham"),
    ("Expansion", "+", False, (r"capacity|expansion|new (?:plant|factory|facility|mine|stores?|smelter)|"
                               r"capital expenditures?|capex|kapasitas|ekspansi|pabrik baru|belanja modal|smelter")),
    ("Customers", "", False, (r"market share|customers?|backlog|order book|new contracts?|contract (?:wins?|awards?)|"
                              r"offtake|pangsa pasar|pelanggan|kontrak baru")),
    ("Outlook", "", False, r"guidance|outlook|we expect|targets?|targeted|forecast|proyeksi|prospek|menargetkan"),
    ("Risk", "-", True, (r"going concern|kelangsungan usaha|pkpu|penundaan kewajiban pembayaran utang|bankrupt\w*|pailit|"
                         r"default(?:ed)?|gagal bayar|material weakness|restat(?:ed|ement)|penyajian kembali|impairment|"
                         r"penurunan nilai|litigation|lawsuits?|gugatan|related[- ]part(?:y|ies)|pihak berelasi|"
                         r"suspen(?:ded|sion|si)|delisting")),
    # what the company does, for the analyst's "business model in two lines": no figure needed
    ("Business", "", True, (r"we (?:design|make|produce|operate|provide|sell)|is a leading|leading provider|integrated|"
                            r"menyediakan|memproduksi|produsen|terkemuka|terintegrasi|bergerak di bidang|kegiatan usaha")),
]
_TERMS = [(c, t, f, re.compile(rf"\b(?:{p})\b", re.IGNORECASE)) for c, t, f, p in TERMS]
FIGURE = re.compile(r"\d[\d.,]*\s?(?:%|(?:percent|per cent|persen|bn|billion|million|miliar|juta|triliun|trillion|"
                    r"tons?|tonnes)\b)|(?:\brp\.?|\bus\$|\$|\busd|\bidr)\s?\d", re.IGNORECASE)
# (weight, words) a link is scored by: prose pages first; report pages are mostly lists of PDFs, which are not read
LINK_WORDS = [
    (3, re.compile(r"about|tentang|profil|business|bisnis|usaha|products?|produk|operations?|operasional|news|berita|"
                   r"press|siaran|investor|\bir\b", re.IGNORECASE)),
    (1, re.compile(r"company|perusahaan|sustainab|keberlanjutan|annual|tahunan|report|laporan|financial|keuangan", re.IGNORECASE)),
]
SKIP_EXT = re.compile(r"\.(?:pdf|jpe?g|png|gif|webp|svg|zip|rar|xlsx?|docx?|pptx?|mp4|mp3)(?:$|\?)", re.IGNORECASE)


def market(symbol: str) -> str | None:
    """'idx', 'us' or None (a coin, a currency, a future: no company documents)."""
    prefix = symbol.upper().partition(":")[0]
    return "idx" if prefix == "IDX" else "us" if prefix in US else None


def path_for(symbol: str) -> Path:
    return CACHE / f"{symbol.upper().replace(':', '-')}.json"


# ── the rule pass ────────────────────────────────────────────────────────────

def _sentences(text: str) -> list[str]:
    """Text to lines a reader can follow: sentences of 25+ characters, at most 300 (a longer one is cut in pieces)."""
    out: list[str] = []
    for raw in text.splitlines():
        s = " ".join(raw.split())
        for part in re.split(r"(?<=[.!?;])\s+(?=[A-Z0-9\"(])", s):
            while len(part) > 300:
                cut = part.rfind(" ", 200, 300)
                cut = cut if cut > 0 else 300
                out.append(part[:cut])
                part = part[cut:].strip()
            if len(part) >= 25:
                out.append(part)
    return out


def scan(text: str) -> tuple[list[str], list[dict[str, Any]]]:
    """(lines, hits) of a text; see mark."""
    lines = _sentences(text)
    return lines, mark(lines)


def mark(lines: list[str]) -> list[dict[str, Any]]:
    """Each hit {line, start, end, cat, tone}, at most one per category per line, in reading order."""
    hits: list[dict[str, Any]] = []
    for i, line in enumerate(lines):
        figure = FIGURE.search(line) is not None
        for cat, tone, alone, rx in _TERMS:
            if (figure or alone) and (m := rx.search(line)):
                hits.append({"line": i, "start": m.start(), "end": m.end(), "cat": cat, "tone": tone})
    return hits


def _pick(hits: list[dict[str, Any]], n: int) -> list[dict[str, Any]]:
    """n hits, taken in turn from each category so one common word cannot fill the view; back in reading order."""
    queues: dict[str, list[dict[str, Any]]] = {}
    for h in hits:
        queues.setdefault(h["cat"], []).append(h)
    out: list[dict[str, Any]] = []
    while len(out) < n and any(queues.values()):
        for q in queues.values():
            if q and len(out) < n:
                out.append(q.pop(0))
    return sorted(out, key=lambda h: (h["line"], h["start"]))


def view(lines: list[str], hits: list[dict[str, Any]], n: int = SHOWN
         ) -> tuple[list[str | None], list[dict[str, Any]], list[int | None]]:
    """The part of a document the view shows: the chosen marked lines with one line either side, None where text is
    left out; the hits renumbered to that list; and where each shown line was in `lines` (None for a gap)."""
    shown = _pick(hits, n)
    keep = sorted({j for h in shown for j in (h["line"] - 1, h["line"], h["line"] + 1) if 0 <= j < len(lines)})
    out: list[str | None] = []
    src: list[int | None] = []
    at: dict[int, int] = {}
    prev = -1
    for j in keep:
        if prev >= 0 and j != prev + 1:
            out.append(None)
            src.append(None)
        at[j] = len(out)
        out.append(lines[j])
        src.append(j)
        prev = j
    return out, [{**h, "line": at[h["line"]]} for h in shown], src


def _doc(url: str, title: str, source: str, lines: list[str], pages: list[int] | None = None) -> dict[str, Any]:
    """A document as the view and the bot get it; `pages` (a PDF's page of each line) adds the page of each shown line."""
    hits = mark(lines)
    shown, marks, src = view(lines, hits)
    out = {"url": url, "title": title[:140], "source": source, "lines": shown, "hits": marks, "found": len(hits),
           "tally": dict(Counter(h["cat"] for h in hits))}
    if pages is not None:
        out["pages"] = [None if j is None else pages[j] for j in src]
    return out


# ── fetching ─────────────────────────────────────────────────────────────────

def _text(html: str) -> tuple[str, str]:
    """(title, readable text) of an HTML page: scripts, menus, footers and hidden blocks (a 10-K's XBRL header) dropped."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "lxml")
    title = " ".join((soup.title.get_text() if soup.title else "").split())
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "form", "iframe", "head", "button"]):
        tag.decompose()
    for tag in soup.find_all(style=re.compile(r"display:\s*none", re.IGNORECASE)):
        tag.decompose()
    # breaks only between blocks: a 10-K wraps every figure in its own inline tag, which a "\n" separator would cut out
    for tag in soup.find_all(["p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "table"]):
        tag.insert_before("\n")
        tag.insert_after("\n")
    for tag in soup.find_all(["td", "th"]):
        tag.insert_after(" ")
    return title, soup.get_text()


def links(base: str, html: str, n: int = MAX_PAGES - 1) -> list[str]:
    """Up to n same-site pages worth reading from a home page: those whose link text or address names investor,
    about, business, products... (LINK_WORDS), most such words first; files and other sites left out."""
    from bs4 import BeautifulSoup

    host = urlparse(base).netloc.lower().removeprefix("www.")
    scored: dict[str, int] = {}
    for a in BeautifulSoup(html, "lxml").find_all("a", href=True):
        url = urldefrag(urljoin(base, str(a["href"]).strip()))[0].rstrip("/")
        p = urlparse(url)
        if p.scheme not in ("http", "https") or p.netloc.lower().removeprefix("www.") != host or SKIP_EXT.search(p.path):
            continue
        if url == base.rstrip("/"):
            continue
        words = a.get_text(" ") + " " + p.path
        score = sum(w * len(rx.findall(words)) for w, rx in LINK_WORDS)
        if score:
            scored[url] = max(score, scored.get(url, 0))
    return [u for u, _ in sorted(scored.items(), key=lambda kv: -kv[1])][:n]


class _Fetcher:
    """One httpx client: a name in every request, robots.txt obeyed per site, a second between requests to a site."""

    def __init__(self, ua: str = UA):
        import httpx

        self.client = httpx.Client(follow_redirects=True, timeout=15, headers={"User-Agent": ua})
        self.ua = ua
        self.robots: dict[str, urllib.robotparser.RobotFileParser] = {}
        self.last: dict[str, float] = {}

    def _wait(self, host: str) -> None:
        time.sleep(max(0.0, 1.0 - (time.time() - self.last.get(host, 0.0))))
        self.last[host] = time.time()

    def allowed(self, url: str) -> bool:
        p = urlparse(url)
        rp = self.robots.get(p.netloc)
        if rp is None:
            rp = urllib.robotparser.RobotFileParser()
            try:
                self._wait(p.netloc)
                r = self.client.get(f"{p.scheme}://{p.netloc}/robots.txt")
                if r.status_code in (401, 403):
                    rp.disallow_all = True  # the standard reading: a site that hides its rules allows nothing
                elif r.status_code < 400:
                    rp.parse(r.text.splitlines())
                else:
                    rp.allow_all = True
            except Exception:  # noqa: BLE001 - no robots.txt to read: nothing is forbidden
                rp.allow_all = True
            self.robots[p.netloc] = rp
        return rp.can_fetch(self.ua, url)

    def html(self, url: str, limit: int = 3_000_000) -> tuple[str, str]:
        """(address after redirects, HTML). ValueError with a plain reason when it is refused, not HTML or too big."""
        if not self.allowed(url):
            raise ValueError("the site's robots.txt asks readers not to fetch it")
        self._wait(urlparse(url).netloc)
        r = self.client.get(url)
        if r.status_code >= 400:
            raise ValueError(f"the site answered HTTP {r.status_code}")
        kind = r.headers.get("content-type", "")
        if "pdf" in kind:
            raise ValueError("a PDF (no PDF reader installed)")
        if "html" not in kind and "xml" not in kind:
            raise ValueError(f"not a web page ({kind.split(';')[0] or 'unknown type'})")
        if len(r.content) > limit:
            raise ValueError(f"too big to read ({len(r.content) / 1e6:.1f} MB)")
        return str(r.url), r.text

    def pdf(self, url: str, until: float, limit: int = PDF_LIMIT) -> bytes:
        """The PDF's bytes, streamed. ValueError with a plain reason when refused, not a PDF, too big or too slow."""
        if not self.allowed(url):
            raise ValueError("the site's robots.txt asks readers not to fetch it")
        self._wait(urlparse(url).netloc)
        buf = bytearray()
        with self.client.stream("GET", url) as r:
            if r.status_code >= 400:
                raise ValueError(f"the site answered HTTP {r.status_code}")
            if int(r.headers.get("content-length") or 0) > limit:
                raise ValueError(f"too big to read ({int(r.headers['content-length']) / 1e6:.0f} MB)")
            for chunk in r.iter_bytes():
                buf += chunk
                if len(buf) > limit:
                    raise ValueError(f"too big to read (over {limit / 1e6:.0f} MB)")
                if time.time() > until:
                    raise ValueError("the download ran past the time limit")
        if not buf.startswith(b"%PDF-"):
            raise ValueError("not a PDF")
        return bytes(buf)

    def json(self, url: str) -> Any:
        self._wait(urlparse(url).netloc)
        r = self.client.get(url)
        if r.status_code >= 400:
            raise ValueError(f"HTTP {r.status_code}")
        return r.json()


def _home(url: str) -> str:
    url = url.strip().rstrip("/")
    return url if re.match(r"https?://", url, re.IGNORECASE) else f"https://{url}"


def _site(f: _Fetcher, home: str, source: str, stop: threading.Event | None, until: float,
          pdfs: list[tuple[int, str, str]] | None = None) -> Iterator[dict[str, Any]]:
    """The home page, then the pages it links to that name investor, about, business... (see links). Every PDF a page
    links to goes into `pdfs` (see pdf_links), read after the filings."""
    queue = [_home(home)]
    seen: set[str] = set()
    first = True
    while queue and len(seen) < MAX_PAGES:
        url = queue.pop(0)
        if (stop is not None and stop.is_set()) or time.time() > until:
            return
        if url in seen:
            continue
        seen.add(url)
        try:
            try:
                url, html = f.html(url)
            except ValueError:
                raise
            except Exception:  # an old site with no https: the same address over http, once
                if not (first and url.startswith("https://")):
                    raise
                url, html = f.html("http://" + url.removeprefix("https://"))
        except Exception as e:  # noqa: BLE001 - one page refused never ends the read
            yield {"url": url, "source": source, "error": _why(e)}
            if first:
                return  # no home page: no links to follow
            continue
        if first:
            seen.add(url.rstrip("/"))  # the address it redirected to
            queue += [u for u in links(url, html) if u not in seen]
            first = False
        if pdfs is not None:
            pdfs += pdf_links(url, html)
        title, text = _text(html)
        yield _doc(url, title, source, _sentences(text))


def pdf_links(base: str, html: str) -> list[tuple[int, str, str]]:
    """(year, name, address) of every PDF a page links to, on any site (a company keeps its files on a CDN); the year is
    the latest 20xx in the link's text or address, 0 when none."""
    from bs4 import BeautifulSoup

    out: list[tuple[int, str, str]] = []
    for a in BeautifulSoup(html, "lxml").find_all("a", href=True):
        url = urldefrag(urljoin(base, str(a["href"]).strip()))[0]
        p = urlparse(url)
        if p.scheme not in ("http", "https") or not p.path.lower().endswith(".pdf"):
            continue
        name = " ".join(a.get_text(" ").split())[:100] or unquote(p.path.rsplit("/", 1)[-1])
        out.append((max((int(y) for y in re.findall(r"20\d\d", f"{name} {url}")), default=0), name, url))
    return out


def _pdf_lines(data: bytes) -> tuple[list[str], list[int], int]:
    """(lines, the PDF page of each line, pages in the file). The layout's line breaks inside a sentence are joined;
    a scanned page has no text and gives no line."""
    import pypdfium2 as pdfium

    pdf = pdfium.PdfDocument(data)
    lines: list[str] = []
    pages: list[int] = []
    try:
        n = len(pdf)
        for i in range(n):
            page = pdf[i]
            tp = page.get_textpage()
            try:
                text = tp.get_text_range()
            finally:
                tp.close()
                page.close()
            text = re.sub(r"(?<![.!?:;])[ \t]*\n[ \t]*(?=\S)", " ", text.replace("\r\n", "\n").replace("\r", "\n"))
            for line in _sentences(text):
                lines.append(line)
                pages.append(i + 1)
    finally:
        pdf.close()
    return lines, pages, n


def _pdf_doc(f: _Fetcher, url: str, title: str, source: str, until: float) -> dict[str, Any]:
    """One PDF as a document, from disk when it was read before (a filed PDF never changes at its address). One with
    no text (scanned images) says so."""
    import hashlib

    keep = CACHE / "pdf" / (hashlib.sha1(url.encode()).hexdigest() + ".json")  # sha1 names the file; it guards nothing
    if keep.exists() and time.time() - keep.stat().st_mtime < PDF_TTL:
        try:
            if isinstance(kept := json.loads(keep.read_text(encoding="utf-8")), dict):
                return kept
        except ValueError:
            pass  # a damaged file (an old build left `null`): read the PDF again and overwrite it
    lines, pages, n = _pdf_lines(f.pdf(url, until))
    if not lines:
        doc: dict[str, Any] = {"url": url, "source": source, "error": f"{n} page{'' if n == 1 else 's'} with no text layer (scanned images): not read"}
    else:
        doc = {**_doc(url, title, source, lines, pages), "pdf_pages": n}
    keep.parent.mkdir(parents=True, exist_ok=True)
    keep.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    return doc


def _pdfs(f: _Fetcher, items: list[tuple[str, str, str]], source: str, stop: threading.Event | None, until: float,
          done: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Each PDF of items [(name, address, title)] as a document, in turn, until `until`; what is left is named in one
    line (PDFs already read are kept, so a later read goes further). `done` is shared by the whole read: an address
    listed twice is read once, and a PDF whose shown lines half repeat an earlier one (BBRI 2025 att4) is named."""
    left = [it for it in items if it[1] not in done["urls"]]
    for k, (name, url, title) in enumerate(left):
        if stop is not None and stop.is_set():
            return
        if time.time() > until:
            n = len(left) - k
            yield {"url": url, "source": source, "error": f"{n} more PDF{'' if n == 1 else 's'} not read: the time limit "
                   "ran out (PDFs already read are kept, so a later read goes on from here)"}
            return
        done["urls"].add(url)
        try:
            doc = _pdf_doc(f, url, title, source, until)
        except Exception as e:  # noqa: BLE001 - one file refused never ends the read
            doc = {"url": url, "source": source, "error": f"{name}: {_why(e)}"}
        if doc.get("found"):
            lines = {x for x in doc["lines"] if x}
            if same := next((n for n, seen in done["shown"] if len(lines & seen) >= len(lines) / 2), None):
                doc = {"url": url, "source": source, "error": f"{name} repeats {same}: not shown twice"}
            else:
                done["shown"].append((name, lines))
        yield doc


PERIOD = {"tw1": "Q1", "tw2": "Q2", "tw3": "Q3", "audit": "FY"}


def _filing(t: str, kind: str, tries: list[tuple[int, str]]) -> tuple[int, str, list[dict[str, Any]]]:
    """(year, period, attachments) of the first filing found among tries [(year, period)], else (0, '', [])."""
    from edgewise.research.idx_company import DAY, _get

    for year, per in tries:
        rows = _get(f"ListedCompany/GetFinancialReport?indexFrom=0&pageSize=12&year={year}&reportType={kind}&EmitenType=s"
                    f"&periode={per}&kodeEmiten={t}&SortColumn=KodeEmiten&SortOrder=asc", f"{kind}-{t}-{year}-{per}", DAY
                    ).get("Results") or []
        if rows:
            return year, per, rows[0].get("Attachments") or []
    return 0, "", []


def _exchange(t: str, f: _Fetcher, stop: threading.Event | None, done: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """What the company filed at idx.id (GetFinancialReport): the LK of its latest quarter, its latest annual report
    (rda) and the LK of its latest audited year (rdf audit, whose filing also carries the annual report parts, read
    once). Every PDF of each filing is read: the statements, cover letters, explanations and checklists. The xlsx and
    XBRL zips hold the tagged statements, which the filing also gives as FinancialStatement-<year>-<period>-<CODE>.pdf."""
    y = datetime.now(UTC).year
    wanted = [("LK", "rdf", [(y, "tw3"), (y, "tw2"), (y, "tw1"), (y - 1, "tw3")]),
              ("annual report", "rda", [(y - 1, "audit"), (y - 2, "audit")]),
              ("LK", "rdf", [(y - 1, "audit"), (y - 2, "audit")])]
    for what, kind, tries in wanted:
        if stop is not None and stop.is_set():
            return
        try:
            year, per, atts = _filing(t, kind, tries)
        except Exception as e:  # noqa: BLE001 - one listing down, the next is still asked
            yield {"url": "https://www.idx.id", "source": f"{what} (idx.id)", "error": _why(e)}
            continue
        if not atts:
            tried = ", ".join(f"{PERIOD[p]} {yy}" for yy, p in tries)
            yield {"url": "https://www.idx.id", "source": f"{what} (idx.id)", "error": f"none filed for {tried}"}
            continue
        source = f"Annual report {year}" if kind == "rda" else f"LK {PERIOD[per]} {year}"  # titles start upper case (D-143)
        pdfs = sorted((str(a.get("File_Name") or ""), "https://www.idx.id" + quote(str(a["File_Path"])))
                      for a in atts if str(a.get("File_Path", "")).lower().endswith(".pdf"))
        yield from _pdfs(f, [(n, u, f"{source} · {n}") for n, u in pdfs], source, stop, time.time() + PDF_BUDGET, done)


def _site_pdfs(f: _Fetcher, found: list[tuple[int, str, str]], stop: threading.Event | None,
               done: dict[str, Any]) -> Iterator[dict[str, Any]]:
    """Every PDF the website's pages link to, newest year first (in the order found within a year)."""
    seen: set[str] = set()
    items = []
    for _year, name, url in sorted(found, key=lambda x: -x[0]):
        if url not in seen:
            seen.add(url)
            items.append((name, url, f"company website · {name}"))
    yield from _pdfs(f, items, "company website (PDF)", stop, time.time() + WEB_PDF_BUDGET, done)


def _why(e: Exception) -> str:
    return str(e)[:160] if isinstance(e, ValueError) else f"{type(e).__name__}: {str(e)[:120]}"


def _idx(symbol: str, f: _Fetcher, stop: threading.Event | None, until: float) -> Iterator[dict[str, Any]]:
    from edgewise.research.idx_company import DAY, _get

    t = symbol.upper().partition(":")[2]
    try:
        prof = _get(f"ListedCompany/GetCompanyProfilesDetail?KodeEmiten={t}&language=id-id", f"profile-{t}", 7 * DAY)
        site = str(((prof.get("Profiles") or [{}])[0]).get("Website") or "").strip()
        why = "the profile names no website"
    except Exception as e:  # noqa: BLE001 - no website, but the annual report below can still be read
        site, why = "", _why(e)
    done: dict[str, Any] = {"urls": set(), "shown": []}
    found: list[tuple[int, str, str]] = []
    if site and site not in ("-", "—"):
        yield from _site(f, site, "company website", stop, until, found)
    else:
        yield {"url": "https://www.idx.id", "source": "idx.id company profile", "error": why}
    yield from _exchange(t, f, stop, done)
    yield from _site_pdfs(f, found, stop, done)


def _us(symbol: str, f: _Fetcher, stop: threading.Event | None, until: float) -> Iterator[dict[str, Any]]:
    t = symbol.upper().partition(":")[2].replace(".", "-")
    sec = _Fetcher(os.environ.get("SEC_USER_AGENT") or UA)
    site = ""
    try:
        cik = next((int(v["cik_str"]) for v in sec.json("https://www.sec.gov/files/company_tickers.json").values()
                    if str(v.get("ticker", "")).upper() == t), None)
        if cik is None:
            raise ValueError(f"{t} is not in EDGAR's ticker list")
        sub = sec.json(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        site = str(sub.get("website") or "")
        recent = sub.get("filings", {}).get("recent", {})
        i = next(k for k, form in enumerate(recent.get("form", [])) if form == "10-K")
        acc = str(recent["accessionNumber"][i]).replace("-", "")
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{recent['primaryDocument'][i]}"
        title, text = _text(sec.html(url, limit=25_000_000)[1])
        yield _doc(url, f"10-K filed {recent['filingDate'][i]} · {title}".strip(" ·"), "10-K (SEC EDGAR)", _sentences(text))
    except StopIteration:
        yield {"url": "https://www.sec.gov/edgar", "source": "10-K (SEC EDGAR)", "error": "no 10-K in the recent filings"}
    except Exception as e:  # noqa: BLE001
        why = _why(e)
        if "403" in why:
            why += " (SEC asks automated readers to name themselves: set SEC_USER_AGENT in .env)"
        yield {"url": "https://www.sec.gov/edgar", "source": "10-K (SEC EDGAR)", "error": why}
    finally:
        sec.client.close()
    if not site:
        try:
            import yfinance as yf

            site = str(yf.Ticker(t).info.get("website") or "")
        except Exception:  # noqa: BLE001, S110 - no website on file: the 10-K stands alone
            pass
    if site and not (stop is not None and stop.is_set()):
        found: list[tuple[int, str, str]] = []
        yield from _site(f, site, "company website", stop, until, found)
        yield from _site_pdfs(f, found, stop, {"urls": set(), "shown": []})


def saved(symbol: str, ttl: float = TTL) -> dict[str, Any] | None:
    p = path_for(symbol)
    if not p.exists() or time.time() - p.stat().st_mtime > ttl:
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def read(symbol: str, stop: threading.Event | None = None, fresh: bool = False) -> Iterator[dict[str, Any]]:
    """Each document as it is read (see the module note); a file under 3 days old is replayed, each document then
    carrying `cached` (when it was read). A full read is saved; one cut short by `stop` is not."""
    mk = market(symbol)
    if mk is None:
        raise ValueError(f"{symbol}: company documents cover IDX and US stocks")
    old = None if fresh else saved(symbol)
    if old is not None:
        for d in old["docs"]:
            yield {**d, "cached": old["read_at"]}
        return
    docs: list[dict[str, Any]] = []
    f = _Fetcher()
    until = time.time() + DEADLINE
    try:
        for d in (_idx if mk == "idx" else _us)(symbol, f, stop, until):
            docs.append(d)
            yield d
    finally:
        f.client.close()
    if (stop is not None and stop.is_set()) or not any("error" not in d for d in docs):
        return  # a read cut short, or one where every page failed (a network blip), is not kept for 3 days
    CACHE.mkdir(parents=True, exist_ok=True)
    path_for(symbol).write_text(json.dumps({"symbol": symbol.upper(), "read_at": datetime.now(UTC).isoformat(timespec="seconds"),
                                            "docs": docs}, ensure_ascii=False), encoding="utf-8")


def summary(data: dict[str, Any], per_doc: int | None = None) -> dict[str, Any]:
    """What a bot reads: per document its source, address, counts by category and its marked lines, those holding a
    figure first (an annual report's contents pages name risk sections without one). About 150 lines in all, at least
    5 a document, so a read of twenty PDFs still fits one answer; the file holds the rest."""
    marked = sum(1 for d in data.get("docs", []) if d.get("found"))
    per_doc = per_doc or max(5, 150 // max(1, marked))
    out = []
    for d in data.get("docs", []):
        if "error" in d:
            out.append({"source": d["source"], "url": d["url"], "not_read": d["error"]})
            continue
        finds: dict[int, dict[str, Any]] = {}  # one entry per line, with every category marked on it
        for h in d["hits"]:
            entry = {"cats": [], "line": d["lines"][h["line"]], **({"page": d["pages"][h["line"]]} if d.get("pages") else {})}
            finds.setdefault(h["line"], entry)["cats"].append(h["cat"])
        out.append({"source": d["source"], "url": d["url"], "title": d["title"], "marked": d["found"],
                    "by_category": d["tally"],
                    "lines": sorted(finds.values(), key=lambda x: FIGURE.search(x["line"]) is None)[:per_doc]})
    return {"symbol": data.get("symbol"), "read_at": data.get("read_at"), "docs": out,
            "note": "Marks are fixed word rules (a term with a figure, or a risk word), not a verdict. Quote the line "
                    "and its address; check a decisive figure against the filing."}


def note(symbol: str) -> str:
    """One sentence for the bot's brief, or '' when nothing was marked."""
    data = saved(symbol)
    docs = [d for d in (data or {}).get("docs", []) if "error" not in d]
    found = sum(d["found"] for d in docs)
    if not found:
        return ""
    tally = Counter()
    for d in docs:
        tally.update(d["tally"])
    top = ", ".join(f"{c} {n}" for c, n in tally.most_common(5))
    rel = str(path_for(symbol)).replace(str(ROOT) + "/", "")
    return (f"Company documents for {symbol}: `{rel}`: {len(docs)} documents (website pages, LK, annual report, PDFs), "
            f"{found} lines marked ({top}). Pass this path to the fundamentals teammate: it reads them "
            f"(`python -m edgewise company-docs {symbol}` prints the short form) and quotes line and address. "
            "Marks are word rules, not a verdict.")
