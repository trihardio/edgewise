"""Step 2b: download the PDFs of the tender / go-private disclosures found by fetch_announcements.py and extract their text.
Plain GET on www.idx.id (the same path as www.idx.co.id/StaticData/...), UA "Edgewise", 1.1 s apart, no login.
PDFs (untrusted) and text go to the scratchpad given by --cache, not into the repo. Needs pypdf (pip install pypdf, scratch venv).
usage: python fetch_pdfs.py --cache <dir> [--pattern <regex>]
"""
from __future__ import annotations
import argparse, csv, hashlib, re, time
from pathlib import Path
import requests

UA = {"User-Agent": "Edgewise"}
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--cache", required=True)
    ap.add_argument("--pattern", default=r"tender|go private|perseroan tertutup|delisting|pembelian kembali saham publik")
    a = ap.parse_args(); cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    import pypdf
    rows = [r for r in csv.DictReader(open(OUT / "announcements_raw.csv", encoding="utf-8"))
            if re.search(a.pattern, r["title"], re.I) and not re.search(r"surat utang|obligasi|sukuk|consent", r["title"], re.I) and r["pdf"]]
    print("pdfs to fetch", len(rows), flush=True)
    for i, r in enumerate(rows):
        key = hashlib.sha1(r["id"].encode()).hexdigest()[:12]
        pdf, txt = cache / f"{key}.pdf", cache / f"{key}.txt"
        if not txt.exists():
            if not pdf.exists():
                time.sleep(1.1)
                try:
                    resp = requests.get(r["pdf"].replace("://www.idx.co.id", "://www.idx.id").replace("://idx.co.id", "://www.idx.id"), headers=UA, timeout=90)  # idx.co.id refuses scripts: never called
                except requests.RequestException as e:
                    print("err", r["code"], r["date"], e.__class__.__name__, flush=True); continue
                if resp.status_code != 200 or not resp.content.startswith(b"%PDF"):
                    print("skip", r["code"], r["date"], resp.status_code, flush=True); continue
                pdf.write_bytes(resp.content)
            try:
                rd = pypdf.PdfReader(str(pdf)); t = "\n".join((p.extract_text() or "") for p in rd.pages)
            except Exception as e:  # noqa: BLE001  scanned or broken PDF: keep the name, empty text
                t = ""; print("pdf err", r["code"], r["date"], e.__class__.__name__, flush=True)
            txt.write_text(t, encoding="utf-8")
        if i % 40 == 0: print(i, flush=True)
    (cache / "index.csv").write_text("key,id,date,code,title,pdf\n" + "\n".join(
        f'{hashlib.sha1(r["id"].encode()).hexdigest()[:12]},"{r["id"]}",{r["date"]},{r["code"]},"{r["title"].replace(chr(34), chr(39))}",{r["pdf"]}' for r in rows), encoding="utf-8")
    print("done", flush=True)

if __name__ == "__main__":
    main()
