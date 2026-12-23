"""Filing times of a few winning trades, straight from data.sec.gov (reachable), against the session our panel used."""
import sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from net import get
want = {"0001130713": "2020-03", "0001650648": "2022-11", "0001314102": "2023-11", "0001070081": "2016-11", "0001006837": "2026-0", "0001377121": "2019-08", "0000023197": "2025-12"}
for c, m in want.items():
    d = json.loads(get(f"https://data.sec.gov/submissions/CIK{c}.json")); rows = []
    for q in [d["filings"]["recent"]] + [x["name"] for x in d["filings"].get("files", [])][:3]:
        if rows: break
        q = q if isinstance(q, dict) else json.loads(get("https://data.sec.gov/submissions/" + q)); rows = [(q["form"][i], q["filingDate"][i], q["acceptanceDateTime"][i], q["reportDate"][i]) for i in range(len(q["form"])) if q["form"][i] in ("10-K", "10-Q") and q["filingDate"][i].startswith(m)]
    print(c, d["name"], rows)
