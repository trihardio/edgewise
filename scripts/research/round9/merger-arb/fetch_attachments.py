"""Step 2d: for tender / go-private disclosures, get the attached documents (lampiran) as well as the cover.
For each (code, date) of a matching row in announcements_raw.csv, ask GetAnnouncement for that company and day, keep every attachment,
download it from www.idx.id (never idx.co.id), extract text with pypdf into <cache>. Plain GET, UA "Edgewise", 1.1 s apart.
Writes data/results/research/round9/merger-arb/attachments_index.csv (code, date, title, attachment name, key). Needs pypdf.
usage: python fetch_attachments.py --cache <dir>
"""
from __future__ import annotations
import argparse, csv, hashlib, re, time
from pathlib import Path
import requests

B = "https://www.idx.id"; UA = {"User-Agent": "Edgewise"}
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"
TITLE = re.compile(r"tender|go private|tertutup|delisting|pembelian kembali saham publik", re.I)
SKIP = re.compile(r"surat utang|obligasi|sukuk|consent|senior notes", re.I)

def get(path: str):
    time.sleep(1.1)
    for _ in range(2):
        try:
            r = requests.get(path if path.startswith('http') else B + path, headers=UA, timeout=90)
            if r.status_code == 200: return r
        except requests.RequestException:
            pass
        time.sleep(3)
    return None

def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--cache", required=True); ap.add_argument("--min-date", default="2023-07-01"); a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    import pypdf
    raw = [r for r in csv.DictReader(open(OUT / "announcements_raw.csv", encoding="utf-8"))
           if TITLE.search(r["title"]) and not SKIP.search(r["title"]) and r["date"] >= a.min_date]
    pairs = sorted({(r["code"], r["date"]) for r in raw})
    print("pairs", len(pairs), flush=True)
    idx = []
    for n, (code, day) in enumerate(pairs):
        d = day.replace("-", "")
        resp = get(f"/primary/ListedCompany/GetAnnouncement?kodeEmiten={code}&emitenType=*&indexFrom=0&pageSize=100&dateFrom={d}&dateTo={d}&lang=id&keyword=")
        if resp is None: print("fail", code, day, flush=True); continue
        for rep in resp.json().get("Replies", []):
            p = rep["pengumuman"]; ttl = p["JudulPengumuman"].strip()
            if not TITLE.search(ttl) or SKIP.search(ttl): continue
            for att in rep.get("attachments") or []:
                url = (att.get("FullSavePath") or "").replace("://www.idx.co.id", "://www.idx.id").replace("://idx.co.id", "://www.idx.id")
                if not url.lower().endswith(".pdf"): continue
                key = hashlib.sha1(url.encode()).hexdigest()[:12]
                txt = cache / f"{key}.txt"
                if not txt.exists():
                    pr = get(url)
                    if pr is None or not pr.content.startswith(b"%PDF"): print("skip", code, day, url[-40:], flush=True); continue
                    pdf = cache / f"{key}.pdf"; pdf.write_bytes(pr.content)
                    try: t = "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(str(pdf)).pages)
                    except Exception as e:  # noqa: BLE001  scanned / broken: keep empty text
                        t = ""; print("pdf err", code, day, e.__class__.__name__, flush=True)
                    txt.write_text(t, encoding="utf-8")
                idx.append({"code": code, "date": day, "title": ttl, "is_attachment": att.get("IsAttachment"), "name": att.get("OriginalFilename"), "key": key, "url": url})
        if n % 25 == 0: print(n, flush=True)
    with open(OUT / "attachments_index.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["code", "date", "title", "is_attachment", "name", "key", "url"]); w.writeheader(); w.writerows(idx)
    print("done", len(idx), flush=True)

if __name__ == "__main__":
    main()
