"""Ticker -> SEC CIK from the same Wikipedia lists (their CIK column) -> data/cik.json. www.sec.gov refuses an anonymous client, so its ticker file is not used."""
import re, json, get_universe_api as g
from pathlib import Path
cik = {}
for n in ("600", "400", "500"):
    for y in (2012, 2015, 2018, 2020, 2022, 2024, 2025, 2027):
        r = g.get(action="query", prop="revisions", titles=f"List of S&P {n} companies", rvlimit=1, rvstart=f"{y}-01-01T00:00:00Z", rvdir="older", rvprop="ids|content", rvslots="main")["query"]["pages"][0].get("revisions")
        if not r: continue
        k = 0
        for row in r[0]["slots"]["main"].get("content", "").split("\n|-"):
            t = g.ticks(row) or re.findall(r"^\s*\|\s*\[?\[?([A-Z][A-Z.]{0,5})\b", row.strip("\n")); c = re.findall(r"\b(0\d{9})\b", row)
            if t and c: cik[t[0].replace(".", "-")] = int(c[-1]); k += 1
        print(n, y, k, len(cik), flush=True)
(Path(__file__).parent / "data/cik.json").write_text(json.dumps(cik))
