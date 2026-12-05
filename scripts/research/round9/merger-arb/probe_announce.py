"""Probe www.idx.id GetAnnouncement for tender-offer disclosures. Plain GET, UA "Edgewise", >=1.1 s between calls, no login.
Raw replies go to the scratchpad. Only the shape is printed."""
import json, sys, time
from pathlib import Path
import requests
B = "https://www.idx.id"; UA = {"User-Agent": "Edgewise"}
SCR = Path("/private/tmp/claude-501/s/169158436435/scratchpad/ma/idxid"); SCR.mkdir(parents=True, exist_ok=True)

def get(path, tag):
    time.sleep(1.1)
    r = requests.get(B + path, headers=UA, timeout=60)
    (SCR / f"{tag}.raw").write_bytes(r.content)
    ok = r.status_code == 200 and "json" in r.headers.get("content-type", "")
    print(f"[{tag}] HTTP {r.status_code} {len(r.content)} B {r.headers.get('content-type','')[:30]}")
    return r.json() if ok else None

if __name__ == "__main__":
    kw = sys.argv[1] if len(sys.argv) > 1 else "penawaran tender"
    j = get(f"/primary/ListedCompany/GetAnnouncement?kodeEmiten=&emitenType=*&indexFrom=0&pageSize=50&dateFrom=20240101&dateTo=20241231&lang=id&keyword={kw.replace(' ', '%20')}", "probe_kw")
    if j is not None:
        print("keys", list(j.keys())[:10] if isinstance(j, dict) else type(j).__name__)
        rows = j.get("Replies") or j.get("data") or j.get("Results") or []
        print("n", len(rows), "ResultCount", j.get("ResultCount") if isinstance(j, dict) else None)
        if rows:
            print("row keys", list(rows[0].keys())[:20])
            print(json.dumps(rows[0], ensure_ascii=False)[:500])
