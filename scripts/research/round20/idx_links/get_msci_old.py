"""MSCI public change lists 2007 to 2014 (same public address as 2015-26, which round 13 fetched). Never used by an earlier round."""
import pathlib, time, requests
D = pathlib.Path(__file__).resolve().parent / "data/msci_old"; s = requests.Session(); s.headers["User-Agent"] = "paper-research-reader"
for y in range(14, 6, -1):
    for m in ("Nov", "Aug", "May", "Feb"):
        for d, k in (("stdindex", "ST"), ("smallcap", "SC")):
            f = D / f"{m}{y:02d}_{k}.pdf"
            if f.exists(): continue
            for a in range(3):
                try:
                    r = s.get(f"https://www.msci.com/eqb/gimi/{d}/MSCI_{m}{y:02d}_{k}PublicList.pdf", timeout=45)
                    if r.status_code == 200 and r.content[:5] == b"%PDF-": f.write_bytes(r.content); print(f.name, len(r.content), flush=True)
                    else: print(f.name, r.status_code, r.headers.get("content-type"), flush=True)
                    break
                except Exception as e: print(f.name, type(e).__name__, flush=True); time.sleep(5)
            time.sleep(1.5)
