"""research/company_docs.py: the word rules, the page text, link picking, robots.txt and the read-and-keep cycle,
all offline (fake pages)."""

import threading
from types import SimpleNamespace

import pytest

from edgewise.research import company_docs as cd


def cats(text: str) -> list[str]:
    return [h["cat"] for h in cd.scan(text)[1]]


def test_a_term_counts_only_with_a_figure_and_a_risk_word_always():
    assert cats("During 2026 the Company's net sales through its direct channels were 40% of total.") == ["Revenue"]
    assert cats("Our revenue comes from many places across the region.") == []  # a term without a figure
    assert cats("The auditor raised a going concern paragraph this year.") == ["Risk"]
    assert cats("Perseroan mengajukan PKPU kepada pengadilan niaga.") == ["Risk"]


def test_indonesian_lines_are_marked():
    got = cats("Pendapatan perseroan meningkat 12% menjadi Rp 1,2 triliun pada semester pertama.")
    assert got == ["Revenue", "Growth"]
    assert cats("PT Janu Putra Sejahtera Tbk menyediakan DOC Parent Stock untuk peternak.") == ["Business"]


def test_a_year_alone_is_not_a_figure():
    assert cats("Revenue recognition policies were updated in 2025 for all segments.") == []


def test_page_text_keeps_inline_figures_in_their_sentence_and_drops_scripts_and_menus():
    html = ("<html><head><title> Apple 10-K </title></head><body><nav>Home About Investors Careers</nav>"
            "<script>var revenue = '99%'</script><div style='display:none'>us-gaap:Revenues 391035</div>"
            "<p>Total net sales <span>were</span> <ix:nonfraction>$391.0</ix:nonfraction> billion in 2026.</p>"
            "<footer>Copyright 2026 all rights reserved</footer></body></html>")
    title, text = cd._text(html)
    lines = cd._sentences(text)
    assert title == "Apple 10-K"
    assert lines == ["Total net sales were $391.0 billion in 2026."]


def test_links_stay_on_the_site_skip_files_and_put_prose_pages_first():
    html = ('<a href="/en/annual-report">Annual report</a><a href="/en/about-us">About us</a>'
            '<a href="https://other.com/about">About them</a><a href="/files/ar2025.pdf">Annual report PDF</a>'
            '<a href="/">Home</a><a href="/en/careers">Careers</a><a href="#top">About</a>')
    got = cd.links("https://www.example.co.id", html)
    assert got == ["https://www.example.co.id/en/about-us", "https://www.example.co.id/en/annual-report"]


def test_view_keeps_marked_lines_with_one_either_side_and_renumbers_hits():
    lines = [f"plain line number {i} with no figure in it" for i in range(10)]
    hits = [{"line": 2, "start": 0, "end": 5, "cat": "Revenue", "tone": ""},
            {"line": 8, "start": 0, "end": 5, "cat": "Risk", "tone": "-"}]
    shown, marks, src = cd.view(lines, hits)
    assert shown == [lines[1], lines[2], lines[3], None, lines[7], lines[8], lines[9]]
    assert [shown[h["line"]] for h in marks] == [lines[2], lines[8]]
    assert src == [1, 2, 3, None, 7, 8, 9]


def test_pick_takes_categories_in_turn():
    hits = [{"line": i, "start": 0, "cat": "Debt"} for i in range(5)] + [{"line": 9, "start": 0, "cat": "Risk"}]
    assert [h["cat"] for h in cd._pick(hits, 2)] == ["Debt", "Risk"]


def test_robots_txt_is_obeyed(monkeypatch):
    f = cd._Fetcher()
    monkeypatch.setattr(f, "_wait", lambda host: None)
    monkeypatch.setattr(f.client, "get", lambda url: SimpleNamespace(status_code=200, text="User-agent: *\nDisallow: /private"))
    assert f.allowed("https://x.co/about")
    assert not f.allowed("https://x.co/private/page")
    with pytest.raises(ValueError, match="robots.txt"):
        f.html("https://x.co/private/page")


PAGES = {
    "https://www.acme.co.id": '<title>Acme</title><a href="/tentang">Tentang kami</a><a href="/berita">Berita</a>'
                              "<p>Acme menyediakan semen untuk proyek infrastruktur nasional.</p>",
    "https://www.acme.co.id/tentang": "<p>Laba bersih naik 30% menjadi Rp 500 miliar pada 2026.</p>",
}


def fake_site(monkeypatch, tmp_path, pages=PAGES):
    from edgewise.research import idx_company

    monkeypatch.setattr(cd, "CACHE", tmp_path)
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: (
        {"Results": []} if "GetFinancialReport" in path else {"Profiles": [{"Website": "www.acme.co.id"}]}))
    monkeypatch.setattr(cd._Fetcher, "allowed", lambda self, url: True)
    monkeypatch.setattr(cd._Fetcher, "_wait", lambda self, host: None)

    def html(self, url, limit=0):
        if url not in pages:
            raise ValueError("the site answered HTTP 404")
        return url, pages[url]
    monkeypatch.setattr(cd._Fetcher, "html", html)


def test_read_follows_links_saves_and_replays(monkeypatch, tmp_path):
    fake_site(monkeypatch, tmp_path)
    docs = list(cd.read("IDX:ACME"))
    assert [d["url"] for d in docs] == ["https://www.acme.co.id", "https://www.acme.co.id/tentang", "https://www.acme.co.id/berita",
                                        "https://www.idx.id", "https://www.idx.id", "https://www.idx.id"]
    assert docs[0]["tally"] == {"Business": 1} and docs[1]["tally"] == {"Profit": 1, "Growth": 1}
    assert docs[2]["error"] == "the site answered HTTP 404"  # one page refused, the read goes on
    # the three filings asked at idx.id (D-147): latest quarter's LK, annual report, audited year's LK; none filed here
    assert [d["source"] for d in docs[3:]] == ["LK (idx.id)", "annual report (idx.id)", "LK (idx.id)"]
    assert all(d["error"].startswith("none filed for") for d in docs[3:])
    again = list(cd.read("IDX:ACME"))
    assert all("cached" in d for d in again) and [d["url"] for d in again] == [d["url"] for d in docs]
    assert "IDX-ACME.json" in cd.note("IDX:ACME") and "Profit 1" in cd.note("IDX:ACME")
    s = cd.summary(cd.saved("IDX:ACME"))
    assert s["docs"][1]["lines"] == [{"cats": ["Profit", "Growth"], "line": "Laba bersih naik 30% menjadi Rp 500 miliar pada 2026."}]


def test_a_stopped_or_failed_read_is_not_kept(monkeypatch, tmp_path):
    fake_site(monkeypatch, tmp_path)
    stop = threading.Event()
    stop.set()
    assert list(cd.read("IDX:ACME", stop=stop)) == []
    fake_site(monkeypatch, tmp_path, pages={})
    docs = list(cd.read("IDX:ACME"))
    assert len(docs) == 4 and all("error" in d for d in docs)  # no home page to follow, none of the 3 filings filed
    assert not cd.path_for("IDX:ACME").exists()


def test_only_stocks_have_company_documents():
    assert cd.market("IDX:BUMI") == "idx" and cd.market("NASDAQ:AAPL") == "us"
    assert cd.market("BINANCE:BTCUSDT") is None and cd.market("COMEX:GC1!") is None
    with pytest.raises(ValueError):
        next(cd.read("BINANCE:BTCUSDT"))


# ── annual reports (PDF) ─────────────────────────────────────────────────────

def make_pdf(pages: list[list[str]]) -> bytes:
    """A real PDF with text in Helvetica, one list of layout lines per page (read by the real PDF engine)."""
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>",
            f"<< /Type /Pages /Kids [{' '.join(f'{4 + 2 * i} 0 R' for i in range(len(pages)))}] /Count {len(pages)} >>".encode(),
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, lines in enumerate(pages):
        stream = ("BT /F1 11 Tf 14 TL 72 720 Td " + " ".join(f"({x}) Tj T*" for x in lines) + " ET").encode()
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> "
                    f"/Contents {5 + 2 * i} 0 R >>".encode())
        objs.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
    out, offsets = b"%PDF-1.4\n", []
    for k, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % k + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)


REPORT = [["Laporan Tahunan 2025 PT Acme Tbk"],
          ["Pendapatan perseroan naik 12% menjadi", "Rp 1,2 triliun pada tahun 2025."],
          ["Perseroan menyediakan semen untuk", "proyek infrastruktur nasional."],
          ["Tidak ada perkara gugatan yang", "material pada tahun buku ini."],
          ["Halaman penutup laporan tahunan ini."]]


def test_a_pdf_is_read_with_its_layout_lines_joined_and_each_line_on_its_page():
    lines, pages, n = cd._pdf_lines(make_pdf(REPORT))
    assert n == 5
    assert "Pendapatan perseroan naik 12% menjadi Rp 1,2 triliun pada tahun 2025." in lines
    i = lines.index("Pendapatan perseroan naik 12% menjadi Rp 1,2 triliun pada tahun 2025.")
    assert pages[i] == 2
    assert [h["cat"] for h in cd.mark([lines[i]])] == ["Revenue", "Growth"]


def fake_filing(monkeypatch, tmp_path, files):
    """idx.id lists `files` as the 2025 annual report (rda) only; the LK listings (rdf) are empty."""
    from edgewise.research import idx_company

    monkeypatch.setattr(cd, "CACHE", tmp_path)
    attachments = [{"File_Name": name, "File_Path": f"/Portals/{name}"} for name in files]
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: (
        {"Results": [{"Attachments": attachments}]} if "year=2025" in path and "reportType=rda" in path else {"Results": []}))
    monkeypatch.setattr(cd, "datetime", SimpleNamespace(now=lambda tz=None: SimpleNamespace(year=2026)))
    fetched = []
    monkeypatch.setattr(cd._Fetcher, "pdf", lambda self, url, until, limit=0: fetched.append(url) or files[url.rsplit("/", 1)[1]])
    return fetched


def exchange(t="ACME"):
    return list(cd._exchange(t, cd._Fetcher(), None, {"urls": set(), "shown": []}))


def test_the_annual_report_names_a_repeated_part_and_is_read_once(monkeypatch, tmp_path):
    cover = make_pdf([["Surat penyampaian laporan tahunan"], ["Hormat kami, Direksi"]])
    files = {"AnnualReport2025-ACME.pdf": cover, "AnnualReport2025-ACME-att1.pdf": make_pdf(REPORT),
             "AnnualReport2025-ACME-att2.pdf": make_pdf(REPORT)}
    fetched = fake_filing(monkeypatch, tmp_path, files)
    docs = exchange()
    assert len(fetched) == 3  # every PDF of the filing is read, the cover letter too (D-147)
    lk_q, report, again, letter, lk_fy = docs  # PDFs in name order: "-att1" sorts before ".pdf"
    assert lk_q["source"] == lk_fy["source"] == "LK (idx.id)" and lk_q["error"].startswith("none filed for Q3 2026")
    assert letter["title"] == "Annual report 2025 · AnnualReport2025-ACME.pdf"
    assert report["title"] == "Annual report 2025 · AnnualReport2025-ACME-att1.pdf" and report["pdf_pages"] == 5
    assert report["tally"] == {"Revenue": 1, "Growth": 1, "Business": 1, "Risk": 1}
    assert report["pages"][report["hits"][0]["line"]] == 2
    assert again["error"] == "AnnualReport2025-ACME-att2.pdf repeats AnnualReport2025-ACME-att1.pdf: not shown twice"
    s = cd.summary({"docs": [report]})
    assert s["docs"][0]["lines"][0]["page"] == 2
    fetched.clear()
    assert len(exchange()) == 5 and fetched == []  # a filed PDF is read once, then kept


def test_each_filing_falls_back_to_earlier_periods(monkeypatch, tmp_path):
    from edgewise.research import idx_company

    fake_filing(monkeypatch, tmp_path, {})
    asked = []
    monkeypatch.setattr(idx_company, "_get", lambda path, name, ttl: asked.append(name) or {"Results": []})
    docs = exchange()
    assert asked == ["rdf-ACME-2026-tw3", "rdf-ACME-2026-tw2", "rdf-ACME-2026-tw1", "rdf-ACME-2025-tw3",
                     "rda-ACME-2025-audit", "rda-ACME-2024-audit", "rdf-ACME-2025-audit", "rdf-ACME-2024-audit"]
    assert docs == [
        {"url": "https://www.idx.id", "source": "LK (idx.id)", "error": "none filed for Q3 2026, Q2 2026, Q1 2026, Q3 2025"},
        {"url": "https://www.idx.id", "source": "annual report (idx.id)", "error": "none filed for FY 2025, FY 2024"},
        {"url": "https://www.idx.id", "source": "LK (idx.id)", "error": "none filed for FY 2025, FY 2024"}]


class _Stream:
    def __init__(self, body: bytes, headers: dict[str, str] | None = None):
        self.status_code, self.headers, self.body = 200, headers or {}, body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def iter_bytes(self):
        yield self.body


def test_a_pdf_download_is_capped_and_checked(monkeypatch):
    import time

    f = cd._Fetcher()
    monkeypatch.setattr(f, "allowed", lambda url: True)
    monkeypatch.setattr(f, "_wait", lambda host: None)
    monkeypatch.setattr(f.client, "stream", lambda method, url: _Stream(b"<html>login</html>"))
    with pytest.raises(ValueError, match="not a PDF"):
        f.pdf("https://x.co/a.pdf", time.time() + 10)
    monkeypatch.setattr(f.client, "stream", lambda method, url: _Stream(b"%PDF-", {"content-length": "999000000"}))
    with pytest.raises(ValueError, match="too big"):
        f.pdf("https://x.co/a.pdf", time.time() + 10)
    monkeypatch.setattr(f.client, "stream", lambda method, url: _Stream(b"%PDF-1.4 tiny"))
    assert f.pdf("https://x.co/a.pdf", time.time() + 10) == b"%PDF-1.4 tiny"


def test_the_bot_reads_lines_with_a_figure_first():
    doc = {"source": "annual report 2025", "url": "u", "title": "t", "found": 2, "tally": {},
           "lines": ["Transactions with Related Parties 112", "Laba bersih naik 30% menjadi Rp 5 miliar."],
           "hits": [{"line": 0, "cat": "Risk"}, {"line": 1, "cat": "Profit"}]}
    assert [x["line"] for x in cd.summary({"docs": [doc]})["docs"][0]["lines"]] == [doc["lines"][1], doc["lines"][0]]


def test_a_damaged_pdf_cache_file_is_read_again_not_trusted(monkeypatch, tmp_path):
    """data/cache/filings/pdf held `null` files (2026-12-04) and every read of BBRI died with 'NoneType has no get'."""
    fetched = fake_filing(monkeypatch, tmp_path, {"AnnualReport2025-ACME.pdf": make_pdf(REPORT)})
    exchange()
    for f in (tmp_path / "pdf").glob("*.json"):
        f.write_text("null", encoding="utf-8")
    docs = exchange()
    assert len(fetched) == 2 and any(d.get("pdf_pages") == 5 for d in docs)
