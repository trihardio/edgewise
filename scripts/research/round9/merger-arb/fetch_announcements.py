"""Step 2a: pull every www.idx.id disclosure whose title matches a tender-offer / takeover / go-private keyword, 2015-2026.
Plain GET, UA "Edgewise", 1.1 s between calls, no login, no forged headers. One year x keyword at a time, paged by 200.
Output: data/results/research/round9/merger-arb/announcements_raw.csv (one row per disclosure, deduped on Id2).
"""
from __future__ import annotations
import csv, sys, time
from pathlib import Path
import requests

B = "https://www.idx.id"; UA = {"User-Agent": "Edgewise"}
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"; OUT.mkdir(parents=True, exist_ok=True)
KEYWORDS = ["penawaran tender", "tender offer", "pengambilalihan", "go private", "pembelian kembali saham publik", "delisting sukarela",
            "perubahan status menjadi perseroan tertutup", "pengendali baru", "pernyataan penawaran"]
YEARS = range(2015, 2027)

def get(path):
    time.sleep(1.1)
    for attempt in range(3):
        try:
            r = requests.get(B + path, headers=UA, timeout=60)
            if r.status_code == 200 and "json" in r.headers.get("content-type", ""):
                return r.json()
            print("  HTTP", r.status_code, path[:90]); 
        except requests.RequestException as e:
            print("  err", e.__class__.__name__)
        time.sleep(3)
    return None

def main() -> None:
    seen: dict[str, dict] = {}
    for kw in KEYWORDS:
        for y in YEARS:
            start = 0; total = None
            while True:
                q = kw.replace(" ", "%20")
                j = get(f"/primary/ListedCompany/GetAnnouncement?kodeEmiten=&emitenType=*&indexFrom={start}&pageSize=200&dateFrom={y}0101&dateTo={y}1231&lang=id&keyword={q}")
                if j is None: break
                rows = j.get("Replies") or []; total = j.get("ResultCount")
                for r in rows:
                    p = r["pengumuman"]; att = r.get("attachments") or []
                    row = seen.setdefault(p["Id2"], {"id": p["Id2"], "date": p["TglPengumuman"][:10], "code": p["Kode_Emiten"].strip(), "title": p["JudulPengumuman"].strip(),
                        "no": p.get("NoPengumuman", ""), "kw": set(), "pdf": ""})
                    row["kw"].add(kw)
                    if att and not row["pdf"]:
                        a = att[0]; row["pdf"] = (a.get("FullSavePath") or "").replace("www.idx.co.id", "www.idx.id")
                start += 200
                if not rows or start >= (total or 0): break
            print(f"{kw!r} {y}: total {total}, unique so far {len(seen)}")
    with open(OUT / "announcements_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id", "date", "code", "title", "no", "keywords", "pdf"])
        for r in sorted(seen.values(), key=lambda r: (r["date"], r["code"])):
            w.writerow([r["id"], r["date"], r["code"], r["title"], r["no"], "|".join(sorted(r["kw"])), r["pdf"]])
    print("rows", len(seen))

if __name__ == "__main__":
    sys.exit(main())
