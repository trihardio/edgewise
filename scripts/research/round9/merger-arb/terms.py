"""Pull offer price, tender period and payment date out of the text of an IDX tender-offer statement (cover or lampiran).
A field that the text does not state stays None: nothing is guessed."""
from __future__ import annotations
import re

MONTHS = {m: i + 1 for i, m in enumerate("januari februari maret april mei juni juli agustus september oktober november desember".split())}
MON = "|".join(MONTHS)
DATE_OPT = re.compile(r"(\d{1,2})\s+(" + MON + r")(?:\s+(\d{4}))?", re.I)
DATE = re.compile(r"(\d{1,2})\s+(" + MON + r")\s+(\d{4})", re.I)

def iso(m) -> str:
    return f"{int(m.group(3)):04d}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"

def idr(s: str):
    s = s.strip().rstrip(".,")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s): return float(s.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+,\d+", s): return float(s.replace(",", "."))
    if re.fullmatch(r"\d+", s): return float(s)
    return None

PRICE_PATS = [
    re.compile(r"tender[^.]{0,200}?harga\s+sebesar\s+(?:Rp\.?|IDR)\s?([\d\.,]+)", re.I),
    re.compile(r"harga\s+penawaran(?:\s+tender)?(?:\s+wajib)?[^.\n]{0,120}?(?:Rp\.?|IDR)\s?([\d\.,]+)", re.I),
    re.compile(r"(?:Rp\.?|IDR)\s?([\d\.,]+)\s*(?:\([^)]{0,80}\))?\s*per\s*(?:lembar\s*)?saham[^.]{0,80}(?:harga penawaran|penawaran tender)", re.I),
]

def extract(text: str) -> dict:
    t = re.sub(r"[ \t\r\f]+", " ", text)
    out = {"price": None, "period_start": None, "period_end": None, "payment_date": None}
    for pat in PRICE_PATS:
        for m in pat.finditer(t):
            v = idr(m.group(1))
            if v: out["price"] = v; break
        if out["price"]: break
    for j in re.finditer(r"periode\s+(?:penawaran|pelaksanaan)(?:\s+tender)?(?:\s+(?:wajib|sukarela))?(?:\s+(?:MTO|tersebut))?", t, re.I):
        ds = [(int(m.group(1)), MONTHS[m.group(2).lower()], int(m.group(3)) if m.group(3) else None) for m in DATE_OPT.finditer(t[j.end(): j.end() + 260])][:2]
        if len(ds) == 2 and ds[1][2]:
            y0 = ds[0][2] or ds[1][2]
            out["period_start"], out["period_end"] = f"{y0:04d}-{ds[0][1]:02d}-{ds[0][0]:02d}", f"{ds[1][2]:04d}-{ds[1][1]:02d}-{ds[1][0]:02d}"
            break
    k = re.search(r"tanggal\s+(?:pembayaran|penyelesaian)[^\n]{0,160}", t, re.I)
    if k:
        m = DATE.search(t[k.start(): k.start() + 260])
        if m: out["payment_date"] = iso(m)
    return out
