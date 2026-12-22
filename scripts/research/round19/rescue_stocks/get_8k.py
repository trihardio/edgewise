"""Earnings announcements from SEC EDGAR: every 8-K with item 2.02 (results of operations) of each priced ticker, with its acceptance time -> data/er.parquet (sym, acc UTC)."""
import json, time, urllib.request, pandas as pd, gzip
from pathlib import Path
D = Path(__file__).parent / "data"
def get(u):
    for i in range(6):
        try:
            time.sleep(.15); r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0", "Accept-Encoding": "gzip"}), timeout=60); b = r.read()
            return json.loads(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b)
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(20 * (i + 1))
        except Exception: time.sleep(5)
    raise SystemExit("EDGAR refuses: " + u)
cik = json.loads((D / "cik.json").read_text())
syms = sorted(set().union(*[set(pd.read_parquet(f, columns=["sym"]).sym.unique()) for f in (D / "px").glob("*.parquet")])); out = []; t0 = time.time(); miss = 0
for n, s in enumerate(syms):
    c = cik.get(s)
    if c is None: miss += 1; continue
    j = get(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
    if j is None: continue
    parts = [j["filings"]["recent"]] + [get("https://data.sec.gov/submissions/" + f["name"]) for f in j["filings"]["files"] if f["filingTo"] >= "2005-01-01"]
    for p in parts:
        if p: out += [(s, a) for f, i, a in zip(p["form"], p["items"], p["acceptanceDateTime"]) if f == "8-K" and "2.02" in (i or "")]
    if n % 200 == 0: print(n, len(out), f"{time.time() - t0:.0f}s", flush=True); pd.DataFrame(out, columns=["sym", "acc"]).to_parquet(D / "er.parquet")
pd.DataFrame(out, columns=["sym", "acc"]).to_parquet(D / "er.parquet"); print("done", len(syms), "no cik", miss, len(out))
