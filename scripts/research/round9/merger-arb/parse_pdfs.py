"""Step 2c: read the cached text of the IDX disclosure covers and pull offer price, tender period, acquirer.
Only fields printed on the cover table are read; a field that is not there stays blank. Needs the cache from fetch_pdfs.py.
usage: python parse_pdfs.py --cache <dir>
"""
from __future__ import annotations
import argparse, csv, hashlib, re
from pathlib import Path

OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"
MONTHS = {m: i + 1 for i, m in enumerate("januari februari maret april mei juni juli agustus september oktober november desember".split())}
DATE_RE = re.compile(r"(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(\d{4})", re.I)

def idr(s: str) -> float | None:
    s = s.strip().rstrip(".,")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s): return float(s.replace(".", "").replace(",", "."))
    if re.fullmatch(r"\d+,\d+", s): return float(s.replace(",", "."))
    if re.fullmatch(r"\d+", s): return float(s)
    return None  # ambiguous such as 1.305: left blank on purpose

def iso(m) -> str:
    return f"{int(m.group(3)):04d}-{MONTHS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"

def parse(t: str) -> dict:
    o = {"price": "", "period_start": "", "period_end": "", "acquirer": "", "price_raw": ""}
    i = t.find("Harga Penawaran Tender")
    if i >= 0:
        m = re.search(r"IDR\s*([\d\.,]+)", t[i:])
        if m:
            o["price_raw"] = m.group(1); v = idr(m.group(1)); o["price"] = "" if v is None else v
    j = t.find("Periode Penawaran Tender")
    if j >= 0:
        ds = [iso(m) for m in DATE_RE.finditer(t[j:j + 900])][:2]
        if len(ds) == 2: o["period_start"], o["period_end"] = ds
    k = t.find("Profil Pengendali Baru")
    if k >= 0 and i > k:
        lines = [ln.strip() for ln in t[k:i].splitlines()]
        names = [ln for ln in lines if re.match(r"^(PT|P\.T\.|[A-Z][A-Za-z&\.\- ]+(Ltd|Limited|Pte|Corporation|Co\.|Inc|Holdings?|Group|Capital|Investment))", ln) and not re.search(r"Profil|Tender|Perusahaan", ln)]
        if names: o["acquirer"] = names[-1]
    return o

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--cache", required=True); a = ap.parse_args()
    cache = Path(a.cache); out = []
    for r in csv.DictReader(open(OUT / "announcements_raw.csv", encoding="utf-8")):
        p = cache / f"{hashlib.sha1(r['id'].encode()).hexdigest()[:12]}.txt"
        if not p.exists(): continue
        t = p.read_text(encoding="utf-8")
        o = parse(t); m = re.search(r"Tanggal dan Waktu\s+(\d\d)-(\d\d)-(\d{4})", t)
        out.append({"code": r["code"], "date": r["date"], "stamp": f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else "", "title": r["title"], **o, "pdf": r["pdf"]})
    with open(OUT / "idx_cover_parsed.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print(len(out), "rows;", sum(1 for x in out if x["price"] != ""), "with price;", sum(1 for x in out if x["period_start"]), "with period")

if __name__ == "__main__":
    main()
