"""HKEX daily share-repurchase reports (every listed company, dead ones in) -> data/hkbb/<date>.xls"""
import time, requests
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; D = H / "data/hkbb"; D.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
none = set((D / "none.txt").read_text().split()) if (D / "none.txt").exists() else set()
for w in pd.bdate_range("2008-01-02", "2026-12-23"):
    k = f"{w:%Y%m%d}"; f = D / f"{k}.xls"
    if f.exists() or k in none: continue
    for n in range(4):
        try: r = S.get(f"https://www3.hkexnews.hk/reports/sharerepur/documents/SRRPT{k}.xls", timeout=40); break
        except requests.RequestException: time.sleep(4 * 2**n)
    else: print("gave up", k, flush=True); continue
    if r.status_code == 200 and r.content[:4] == b"\xd0\xcf\x11\xe0": t = f.with_suffix(".part"); t.write_bytes(r.content); t.rename(f)
    elif r.status_code == 404: open(D / "none.txt", "a").write(k + "\n")
    else: print(k, r.status_code, flush=True); time.sleep(20)
    time.sleep(.2)
print("files", len(list(D.glob("*.xls"))))
