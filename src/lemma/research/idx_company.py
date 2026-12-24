"""Company, ownership, financials and corporate actions for one IDX stock, for research/stock.py.

    sections(ticker, snap, usd_idr)   {company, ownership, financials, actions, errors, sources, unavailable}

Sources, all free and fetched with a plain request (endpoints and field checks: vault note "IDX Stock Analysis
Sources", 2026-11-25):
  - www.idx.id GetCompanyProfilesDetail: profile, directors, commissioners, shareholders, subsidiaries, dividends, bonds
  - www.idx.id GetAnnouncement: the company's disclosures (general meetings, public expose, dividends, rights issues)
  - www.idx.id GetCalendar: dated events ahead
  - Yahoo Finance statements (yfinance), in the company's REPORTING currency. Yahoo's ready-made ratios are not used:
    for a company that reports in dollars they divide a rupiah price by dollar figures (BUMI: P/B 30,999). Ratios
    here are computed from the statements, converted at one stated exchange rate.
The idx.id endpoints are undocumented; each answer is kept on disk (profile 7 days, the rest 6 hours) and requests are
a second apart. Each section returns a layout the tab draws as given: headline, flags, tiles, tables, notes.
"""

from __future__ import annotations

import itertools
import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import pandas as pd

from lemma.data.market import ROOT

CACHE = ROOT / "data" / "cache" / "stock"
BASE = "https://www.idx.id/primary/"
DAY = 86_400
KINDS = {"RUPS": ("rups", "rapat umum"), "Public Expose": ("public expose", "paparan publik"),
         "Dividend": ("dividen",), "Rights issue": ("hmetd", "right issue", "penawaran umum terbatas"),
         "Stock split": ("stock split", "pemecahan"), "Financial report": ("laporan keuangan",)}
_last = 0.0


def _get(path: str, name: str, ttl: float) -> Any:
    """One idx.id answer, from disk while fresh. A plain request, at most one a second."""
    global _last
    f = CACHE / f"{name}.json"
    if f.exists() and time.time() - f.stat().st_mtime < ttl:
        return json.loads(f.read_text(encoding="utf-8"))
    time.sleep(max(0.0, 1.0 - (time.time() - _last)))
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Lemma"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    _last = time.time()
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out), encoding="utf-8")
    return out


def _date(v: Any) -> str | None:
    s = str(v or "")[:10]
    return s if s and not s.startswith(("1900", "1911", "0001")) else None


def _big(v: float | None, cur: str = "") -> str:
    if v is None:
        return "—"
    a, sign = abs(v), "−" if v < 0 else ""
    body = f"{a / 1e12:,.2f}T" if a >= 1e12 else f"{a / 1e9:,.1f}B" if a >= 1e9 else f"{a / 1e6:,.1f}M" if a >= 1e6 else f"{a:,.0f}"
    return f"{sign}{cur}{' ' if cur else ''}{body}"


# ── profile: company and ownership ────────────────────────────────────────────────────────────────
def company(d: dict[str, Any]) -> dict[str, Any]:
    p = (d.get("Profiles") or [{}])[0]
    def yes(b: Any) -> str:
        return "Yes" if b else "No"

    tables = []
    if d.get("Direktur"):
        tables.append({"title": f"Directors ({len(d['Direktur'])})", "columns": ["Name", "Position", "Affiliated"],
                       "rows": [[x.get("Nama"), str(x.get("Jabatan") or "").title(), yes(x.get("Afiliasi"))] for x in d["Direktur"]]})
    if d.get("Komisaris"):
        ind = sum(bool(x.get("Independen")) for x in d["Komisaris"])
        tables.append({"title": f"Commissioners ({len(d['Komisaris'])})", "note": f"{ind} independent",
                       "columns": ["Name", "Position", "Independent"],
                       "rows": [[x.get("Nama"), str(x.get("Jabatan") or "").title(), yes(x.get("Independen"))] for x in d["Komisaris"]]})
    if d.get("AnakPerusahaan"):
        tables.append({"title": f"Subsidiaries ({len(d['AnakPerusahaan'])})", "note": "as filed with the exchange",
                       "columns": ["Name", "Business", "Held %", "Assets", "Status"],
                       "rows": [[x.get("Nama"), x.get("BidangUsaha"), x.get("Persentase"),
                                 _big(x.get("JumlahAset"), str(x.get("MataUang") or "")) if str(x.get("Satuan") or "").upper() == "PENUH"
                                 else f"{x.get('JumlahAset')} {x.get('MataUang') or ''} ({x.get('Satuan')})", x.get("StatusOperasi")]
                                for x in d["AnakPerusahaan"]]})
    bonds = [x for x in d.get("BondsAndSukuk") or [] if _date(x.get("MatureDate"))]
    if bonds:
        tables.append({"title": f"Listed bonds ({len(bonds)})", "note": "debt that has to be repaid or rolled on these dates",
                       "columns": ["Issue", "Matures", "Rating", "Nominal", "Coupon"],
                       "rows": [[x.get("NamaEmisi"), _date(x.get("MatureDate")), x.get("Rating"), _big(x.get("Nominal"), "Rp"), x.get("Margin")]
                                for x in sorted(bonds, key=lambda x: str(x.get("MatureDate")))]})
    tiles = [{"label": "Sector", "value": str(p.get("Sektor") or p.get("Industri") or "—"),
              "note": " · ".join(str(p[k]) for k in ("Industri", "SubIndustri") if p.get(k))},
             {"label": "Listed since", "value": _date(p.get("TanggalPencatatan")) or "—", "note": f"board: {p.get('PapanPencatatan') or 'n/a'}"},
             {"label": "Share registrar (BAE)", "value": str(p.get("BAE") or "Not disclosed")},
             {"label": "Website", "value": str(p.get("Website") or "—").strip()}]
    return {"about": str(p.get("KegiatanUsahaUtama") or "").strip() or None, "tiles": tiles, "tables": tables,
            "notes": [*([f"Head office: {p.get('Alamat')}."] if p.get("Alamat") else []),
                      "Position titles are the exchange's own (Indonesian)."],
            "headline": f"{p.get('NamaEmiten') or ''}: {p.get('KegiatanUsahaUtama') or 'business not described'}"
                        f" ({p.get('SubIndustri') or p.get('Industri') or 'sector n/a'}).",
            "_sector": p.get("SubIndustri") or p.get("Industri")}


def ownership(d: dict[str, Any], listed: float | None) -> dict[str, Any] | None:
    rows = [x for x in d.get("PemegangSaham") or [] if (x.get("Jumlah") or 0) > 0]
    if not rows:
        return None
    words = {"Lebih dari 5%": "Holder above 5%", "Masyarakat Non Warkat": "Public, scripless", "Masyarakat Warkat": "Public, paper certificates",
             "Saham Treasury": "Treasury shares", "Direksi": "Director", "Komisaris": "Commissioner"}
    rows.sort(key=lambda x: -(x.get("Persentase") or 0))
    ctrl = [x for x in rows if x.get("Pengendali")]
    # the public groups and the company's own treasury shares are rows too, but not holders
    big = [x for x in rows if (x.get("Persentase") or 0) >= 5
           and not str(x.get("Kategori") or "").startswith(("Masyarakat", "Saham Treasury"))]
    pub = sum(x.get("Persentase") or 0 for x in rows if str(x.get("Kategori") or "").startswith("Masyarakat"))
    cp = sum(x.get("Persentase") or 0 for x in ctrl)
    flags = []
    if cp >= 50:
        flags.append(f"The controlling holder has {cp:.2f}%: minority holders cannot outvote it at a general meeting.")
    total = sum(x.get("Jumlah") or 0 for x in rows)
    named = sum(x.get("Persentase") or 0 for x in rows)
    if (total < 0.95 * listed) if listed else named < 95:
        gap = ("The exchange's list is incomplete: it covers " + (f"{_big(total)} of {_big(listed)} listed shares" if listed else f"{named:.0f}% of the shares")
               + ", so large holders may be missing.")
        head = (f"{ctrl[0]['Nama']} controls {cp:.2f}%; the" if ctrl else "The") + f" public holds {pub:.2f}%. {gap}"
    else:
        gap = ""
        head = ((f"{ctrl[0]['Nama']} controls {cp:.2f}%" if ctrl else "No controlling holder is named")
                + f"; {len(big)} holder{'s' if len(big) != 1 else ''} above 5%; the public holds {pub:.2f}%.")
    if ctrl:
        top = {"label": "Controlling holder", "value": f"{cp:.2f}%", "note": ctrl[0]["Nama"]}
    elif big:
        top = {"label": "Largest holder named" if gap else "Largest holder", "value": f"{big[0]['Persentase']:.2f}%",
               "note": f"{big[0].get('Nama')} (the exchange names no controller)"}
    else:
        top = {"label": "Largest holder", "value": "Not known" if gap else "Under 5%",
               "note": "the exchange's list is incomplete" if gap else "the exchange names no holder above 5%"}
    return {
        "headline": head,
        "flags": flags,
        "tiles": [top,
                  {"label": "Public", "value": f"{pub:.2f}%", "note": "holders under 5%, as the exchange groups them"},
                  {"label": "Listed shares", "value": _big(listed), "note": f"profile rows add up to {_big(total)}"}],
        "tables": [{"title": "Shareholders", "note": "the exchange's company profile",
                    "columns": ["Holder", "Group", "Shares", "%", "Controller"],
                    "rows": [[x.get("Nama"), words.get(x.get("Kategori"), x.get("Kategori")), f"{x.get('Jumlah') or 0:,.0f}",
                              x.get("Persentase"), "Yes" if x.get("Pengendali") else ""] for x in rows]}],
        "notes": [("\"Public\" is not the free float. The exchange publishes a free-float ratio quarterly in a separate file "
                   "(not loaded here), and broker apps compute their own: for BUMI the exchange said 43.11% (30 Sep 2026) while "
                   "one broker app showed 31.08%."),
                  "Holders between 1% and 5% and the investor-type split are in monthly exchange and KSEI files (not loaded here)."],
    }


# ── corporate actions ─────────────────────────────────────────────────────────────────────────────
DIVIDENDS = {"dt": "Cash dividend", "dti": "Interim cash dividend", "Tunai Final": "Final cash dividend",
             "Jadwal Aksi Korporasi Dividen Tunai Interim": "Interim cash dividend"}
# the exchange calendar's dividend days: its words, ours, the field of the dividend row with that date
DIV_DAYS = (("tanggal ex", "Dividend ex-date: bought from this day on, the share comes without it", "TanggalExRegulerDanNegosiasi"),
            ("tanggal dps", "Dividend record date: the owners of this day are paid", "TanggalDPS"),
            ("tanggal pembayaran", "Dividend payment day", "TanggalPembayaran"))


def _kind(title: str) -> str | None:
    t = title.lower()
    return next((k for k, words in KINDS.items() if any(w in t for w in words)), None)


def dividends(d: dict[str, Any]) -> list[dict[str, Any]]:
    """The profile's dividends, each once: a corrected notice puts the same row in twice (BMRI, December 2026)."""
    out: list[dict[str, Any]] = []
    for x in d.get("Dividen") or []:
        if x not in out:
            out.append(x)
    return out


def actions(t: str, d: dict[str, Any], today: datetime) -> dict[str, Any]:
    today = today.astimezone(ZoneInfo("Asia/Jakarta"))
    day0 = today.strftime("%Y-%m-%d")
    hist: list[dict[str, Any]] = []
    upcoming: list[dict[str, Any]] = []
    divs = dividends(d)
    for x in divs:
        per, tot = x.get("CashDividenPerSaham") or 0, x.get("CashDividenTotal") or 0
        cum, pay = _date(x.get("TanggalCum")) or "", _date(x.get("TanggalPembayaran"))
        (upcoming if cum >= day0 else hist).append(
            {"date": cum, "kind": "Dividend",
             "title": f"{DIVIDENDS.get(x.get('Jenis'), x.get('Jenis') or 'Dividend')}, book year {x.get('TahunBuku')} (cum date)",
             "note": f"ex-date {_date(x.get('TanggalExRegulerDanNegosiasi')) or 'n/a'}, {'pays' if (pay or '') >= day0 else 'paid'} {pay or 'n/a'}",
             "value": f"Rp{per:,.2f} a share" if per else _big(tot, "Rp") + " in total" if tot else None})
    since = (today - timedelta(days=365)).strftime("%Y%m%d")
    q = urllib.parse.urlencode({"kodeEmiten": t, "emitenType": "*", "indexFrom": 0, "pageSize": 200, "dateFrom": since,
                                "dateTo": today.strftime("%Y%m%d"), "lang": "id", "keyword": ""})
    ann = _get(f"ListedCompany/GetAnnouncement?{q}", f"ann-{t}", 6 * 3600)
    for r in ann.get("Replies") or []:
        a = r.get("pengumuman") or {}
        title = " ".join(str(a.get("JudulPengumuman") or "").split())
        k = _kind(title)
        if k:
            hist.append({"date": _date(a.get("TglPengumuman")) or "", "kind": k, "title": title, "note": "disclosure"})
    cum_dates = {_date(x.get("TanggalCum")) for x in divs}
    for m in (today, (today.replace(day=1) + timedelta(days=32)).replace(day=1)):
        cq = urllib.parse.urlencode({"start": 0, "length": 9999, "range": "m", "date": m.strftime("%Y%m%d"), "code": t, "lang": "id", "search": ""})
        cal = _get(f"Home/GetCalendar?{cq}", f"cal-{t}-{m:%Y%m}", 6 * 3600)
        for x in cal.get("Results") or []:
            desc, day = " ".join(str(x.get("description") or "").split()), _date(x.get("start")) or ""
            if day in cum_dates and "tanggal cum" in desc.lower():
                continue  # the same event as the dividend row above, without its amount
            kind = _kind(desc) or ("Bond maturity" if x.get("Jenis") == "obligasiJatuhTempo" else "Event")
            row = {"date": day, "kind": kind, "title": desc, "note": "exchange calendar"}
            step = next((s for s in DIV_DAYS if s[0] in desc.lower()), None) if "dividen" in desc.lower() else None  # a split has an ex-date too
            if step:
                per = next((v for x in divs if _date(x.get(step[2])) == day and (v := x.get("CashDividenPerSaham"))), None)
                row |= {"kind": "Dividend", "title": step[1], "value": f"Rp{per:,.2f} a share" if per else None}
            to = upcoming if day >= day0 else hist
            if row not in to:
                to.append(row)
    hist.sort(key=lambda r: r["date"], reverse=True)
    upcoming.sort(key=lambda r: r["date"])
    kinds = [k for k in KINDS if any(r["kind"] == k for r in hist + upcoming)]
    last_div = next((r for r in hist if r["kind"] == "Dividend" and "book year" in r["title"]), None)
    notes = [("Disclosure titles are the company's own (Indonesian). The exchange's dividend and rights history is incomplete "
              "for some stocks, so an empty list is not proof that nothing happened."),
             "Warrants, stock splits, bonus shares and reverse splits show here only when a disclosure title names them."]
    return {"upcoming": upcoming, "history": hist, "kinds": kinds, "notes": notes,
            "tiles": [{"label": "Events ahead", "value": str(len(upcoming)), "note": "this month and next, exchange calendar"},
                      {"label": "Last dividend on file", "value": (last_div or {}).get("date") or "None", "note": (last_div or {}).get("title", "")}]}


# ── financials (Yahoo statements, own ratios) ─────────────────────────────────────────────────────
ROWS = {"income": [("Revenue", "Total Revenue"), ("Gross profit", "Gross Profit"), ("Operating income", "Operating Income"),
                   ("EBITDA", "EBITDA"), ("Net income, owners", "Net Income"), ("Net income, minority holders", "Minority Interests")],
        "balance": [("Cash", "Cash And Cash Equivalents"), ("Current assets", "Current Assets"), ("Total assets", "Total Assets"),
                    ("Current liabilities", "Current Liabilities"), ("Total liabilities", "Total Liabilities Net Minority Interest"),
                    ("Total debt", "Total Debt"), ("Equity, owners", "Stockholders Equity"), ("Equity, minority holders", "Minority Interest")],
        "cash": [("Cash from operations", "Operating Cash Flow"), ("Capital expenditure", "Capital Expenditure"), ("Free cash flow", "Free Cash Flow")]}


def _statements(t: str) -> dict[str, Any]:
    f = CACHE / f"fin-{t}.json"
    if f.exists() and time.time() - f.stat().st_mtime < DAY:
        return json.loads(f.read_text(encoding="utf-8"))
    import yfinance as yf

    tk = yf.Ticker(f"{t}.JK")
    out: dict[str, Any] = {}
    tables = (("income_a", "income_stmt"), ("income_q", "quarterly_income_stmt"), ("balance_a", "balance_sheet"),
              ("balance_q", "quarterly_balance_sheet"), ("cash_a", "cashflow"), ("cash_q", "quarterly_cashflow"))
    with ThreadPoolExecutor(4) as ex:  # one Ticker per call: yfinance keeps state on the object
        got = dict(ex.map(lambda x: (x[0], getattr(yf.Ticker(f"{t}.JK"), x[1])), tables))
    for key, df in got.items():
        out[key] = {} if df is None or df.empty else {
            str(pd.Timestamp(c).date()): {str(i): (None if pd.isna(v) else float(v)) for i, v in df[c].items()} for c in df.columns}
    try:
        info = tk.info or {}
    except Exception:  # noqa: BLE001 - Yahoo's info call fails often; the statements still stand
        info = {}
    out["info"] = {k: info.get(k) for k in ("financialCurrency", "targetMeanPrice", "targetHighPrice", "targetLowPrice",
                                            "numberOfAnalystOpinions", "longBusinessSummary")}
    if not out["income_a"] and not out["income_q"]:
        raise ValueError("Yahoo has no financial statements for this stock")
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out), encoding="utf-8")
    return out


def financials(t: str, snap: dict[str, Any], usd_idr: float | None, bank: bool = False) -> dict[str, Any]:
    """`bank`: a bank's deposits and loans run through its cash flow and its 'debt' is its business, so the cash-backing,
    debt and current-ratio checks are skipped for the financial sector."""
    s = _statements(t)
    cur = str(s["info"].get("financialCurrency") or "IDR")
    fx = 1.0 if cur == "IDR" else usd_idr if cur == "USD" else None
    unit, div = (("Rp billion", 1e9) if cur == "IDR" else (f"{cur} million", 1e6))

    def table(title: str, kind: str, freq: str, n: int) -> dict[str, Any] | None:
        cols = sorted(s[f"{kind}_{freq}"])[-n:][::-1]
        rows = [[label, *[None if s[f"{kind}_{freq}"][c].get(key) is None else round(s[f"{kind}_{freq}"][c][key] / div, 1) for c in cols]]
                for label, key in ROWS[kind] if any(s[f"{kind}_{freq}"][c].get(key) is not None for c in cols)]
        return {"title": title, "note": unit, "columns": ["", *cols], "rows": rows} if cols and rows else None

    tables = [x for x in (table("Income statement, by quarter", "income", "q", 5), table("Income statement, by fiscal year", "income", "a", 4),
                          table("Balance sheet, by quarter", "balance", "q", 4), table("Cash flow, by fiscal year", "cash", "a", 4),
                          table("Cash flow, by quarter", "cash", "q", 5)) if x]

    def last(kind: str, freq: str, key: str) -> tuple[float | None, str | None]:
        for c in sorted(s[f"{kind}_{freq}"], reverse=True):
            v = s[f"{kind}_{freq}"][c].get(key)
            if v is not None:
                return v, c
        return None, None

    ni, fy = last("income", "a", "Net Income")
    rev, _ = last("income", "a", "Total Revenue")
    fcf, fcf_y = last("cash", "a", "Free Cash Flow")
    cfo, _ = last("cash", "a", "Operating Cash Flow")
    eq, bq = last("balance", "q", "Stockholders Equity")
    mi, _ = last("balance", "q", "Minority Interest")
    debt, _ = last("balance", "q", "Total Debt")
    cash, _ = last("balance", "q", "Cash And Cash Equivalents")
    ca, _ = last("balance", "q", "Current Assets")
    cl, _ = last("balance", "q", "Current Liabilities")
    mcap = snap.get("market_cap")
    conv = f" at {fx:,.0f} rupiah per {cur}" if fx and cur != "IDR" else ""
    tiles: list[dict[str, Any]] = [{"label": "Reporting currency", "value": cur,
                                    "note": "figures below are in this currency" + (conv.replace(" at", "; ratios converted at") if conv else "")}]

    def tile(label: str, value: float | None, fmt: str, note: str) -> None:
        if value is not None:
            tiles.append({"label": label, "value": fmt.format(value), "note": note})

    if fx and mcap:
        tile("P/E, last fiscal year", mcap / (ni * fx) if ni and ni > 0 else None, "{:,.1f}×", f"market value ÷ FY{str(fy)[:4]} profit to owners{conv}")
        tile("P/B", mcap / (eq * fx) if eq and eq > 0 else None, "{:,.2f}×", f"market value ÷ owners' equity ({bq}){conv}")
        tile("P/S, last fiscal year", mcap / (rev * fx) if rev and rev > 0 else None, "{:,.2f}×", "market value ÷ revenue")
    tile("Return on equity", 100 * ni / eq if ni is not None and eq and eq > 0 else None, "{:,.1f}%", f"FY{str(fy)[:4]} profit ÷ owners' equity")
    tile("Net margin", 100 * ni / rev if ni is not None and rev else None, "{:,.1f}%", f"FY{str(fy)[:4]}")
    if bank:
        debt = cash = ca = cl = cfo = fcf = None
    tile("Debt to equity", debt / (eq + (mi or 0)) if debt is not None and eq and eq + (mi or 0) > 0 else None, "{:,.2f}", "total debt ÷ total equity")
    tile("Current ratio", ca / cl if ca and cl else None, "{:,.2f}", "current assets ÷ current liabilities")
    if debt is not None and cash is not None:
        tiles.append({"label": "Net debt", "value": _big(debt - cash, cur), "note": f"total debt − cash ({bq})"})
    n, mean = s["info"].get("numberOfAnalystOpinions"), s["info"].get("targetMeanPrice")
    if n and mean:
        tiles.append({"label": "Analyst mean target", "value": f"{mean:,.0f}", "note": f"{n} analyst{'s' if n != 1 else ''} (Yahoo)"
                      + ("; too few to call a consensus" if n < 5 else "")})
    flags = []
    if ni is not None and ni <= 0:
        flags.append(f"Loss in FY{str(fy)[:4]}: {_big(ni, cur)} to owners.")
    if ni and ni > 0 and fcf is not None and fcf < 0:
        flags.append(f"Profit is not backed by cash: FY{str(fy)[:4]} profit {_big(ni, cur)} against free cash flow {_big(fcf, cur)} (FY{str(fcf_y)[:4]}).")
    if ni and ni > 0 and cfo is not None and cfo < 0.5 * ni:
        flags.append(f"Cash from operations {_big(cfo, cur)} is under half of the profit {_big(ni, cur)}.")
    if eq and mi and mi / (eq + mi) > 0.3:
        flags.append(f"{100 * mi / (eq + mi):.0f}% of the equity belongs to minority holders of subsidiaries, not to this stock's holders.")
    if ca and cl and ca / cl < 1:
        flags.append(f"Current ratio {ca / cl:.2f}: short-term bills are larger than short-term assets.")
    qcols = sorted(s["income_q"])
    gaps = [b for a, b in itertools.pairwise(qcols) if (pd.Timestamp(b) - pd.Timestamp(a)).days > 100]
    notes = [(f"Source: Yahoo Finance statements for {t}.JK, in {cur}. Ratios are computed here from those statements; Yahoo's own "
              "ratio fields are not used (they mix a rupiah price with dollar figures for dollar reporters)."),
             "The official filings (PDF and tagged spreadsheet) are on the exchange's site; they are not parsed here."]
    if gaps:
        notes.append("Yahoo is missing at least one quarter before " + ", ".join(gaps) + ", so no trailing-12-month figure is shown.")
    if "Operating Cash Flow" not in {k for c in s["cash_a"].values() for k, v in c.items() if v is not None}:
        notes.append("Yahoo has no operating cash flow for this company (it files a direct-method cash flow statement), so "
                     "profit is checked against free cash flow only.")
    if bank:
        notes.append("Financial-sector company: the cash-flow, debt and current-ratio checks do not apply and are not run.")
    if cur not in ("IDR", "USD"):
        notes.append(f"No exchange rate for {cur} is loaded, so price ratios are not shown.")
    head = (f"FY{str(fy)[:4]} profit to owners {_big(ni, cur)} on revenue {_big(rev, cur)}" if ni is not None and rev else "Statements loaded")
    return {"headline": head + (f"; {len(flags)} warning{'s' if len(flags) != 1 else ''} below." if flags else "; no warning from the checks run."),
            "tone": "bad" if len(flags) >= 2 else "warn" if flags else "good", "flags": flags, "tiles": tiles, "tables": tables,
            "notes": notes, "as_of": qcols[-1] if qcols else None, "_about": s["info"].get("longBusinessSummary")}


def sections(t: str, snap: dict[str, Any], usd_idr: float | None = None, tech: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"errors": [], "sources": [], "unavailable": [
        {"panel": "Analyst target-price list by firm and date",
         "why": "Free data has only the count and the mean, high and low target (Yahoo).", "needs": "a broker's research feed"},
        {"panel": "Free float and investor-count (SID) history",
         "why": "The exchange publishes these quarterly as spreadsheets; they are not loaded yet.", "needs": "a spreadsheet reader for the exchange's files"}]}
    today = datetime.now(UTC)
    prof: dict[str, Any] = {}
    ex = ThreadPoolExecutor(1)
    ready = ex.submit(_statements, t)  # Yahoo answers while the exchange's requests keep their one second apart
    ex.shutdown(wait=False)
    try:
        prof = _get(f"ListedCompany/GetCompanyProfilesDetail?KodeEmiten={t}&language=id-id", f"profile-{t}", 7 * DAY)
        out["company"] = company(prof)
        out["ownership"] = ownership(prof, snap.get("listed_shares"))
        out["sources"].append("www.idx.id company profile: business, board, shareholders, subsidiaries, dividends, bonds")
    except Exception as e:  # noqa: BLE001 - each section stands alone
        out["errors"].append(f"Company and ownership: {type(e).__name__}: {str(e)[:140]}")
    try:
        out["actions"] = actions(t, prof, today)
        out["sources"].append("www.idx.id disclosures (12 months) and listed-company calendar")
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"Corporate action: {type(e).__name__}: {str(e)[:140]}")
    try:
        sector = str(((prof.get("Profiles") or [{}])[0]).get("Sektor") or "")
        ready.result()
        fin = financials(t, snap, usd_idr, bank=sector.strip().lower() == "keuangan")
        about = fin.pop("_about", None)
        out["financials"] = fin
        out["sources"].append(f"Yahoo Finance financial statements for {t}.JK")
        from lemma.research import quality

        s = _statements(t)  # cached by the call above
        cur = str(s["info"].get("financialCurrency") or "IDR")
        out["quality"] = quality.assess(s, snap.get("market_cap"), 1.0 if cur == "IDR" else usd_idr if cur == "USD" else None,
                                        cur, bank=sector.strip().lower() == "keuangan", tech=tech)
        if about and out.get("company"):
            out["company"]["about"] = f"{out['company'].get('about') or ''}. {about}".strip(". ").strip()
    except Exception as e:  # noqa: BLE001
        out["errors"].append(f"Financials: {type(e).__name__}: {str(e)[:140]}")
    if out.get("company"):
        out["company"].pop("_sector", None)
    return out
