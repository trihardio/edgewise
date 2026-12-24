"""Twelve random 8-K 2.02 acceptance times of the table against data.sec.gov (one request a second)."""
from base import *; import duckdb, json, time, urllib.request
k = duckdb.sql(f"select j, an, et from '{RS}/round20/us_text/data/k8.parquet' where items like '%2.02%' and et > '2025-06-01' order by an").df().sample(12, random_state=5); ok = 0
for r in k.itertuples():
    q = urllib.request.Request(f"https://data.sec.gov/submissions/CIK{int(ciks[r.j]):010d}.json", headers={"User-Agent": "paper-research-reader"})
    try: s = json.load(urllib.request.urlopen(q, timeout=30))["filings"]["recent"]
    except Exception as x: print("refused", x); break
    if r.an in s["accessionNumber"]: i = s["accessionNumber"].index(r.an); a = pd.Timestamp(s["acceptanceDateTime"][i]).tz_convert("America/New_York").tz_localize(None); print(r.an, "table", r.et, "SEC", a, s["items"][i], s["filingDate"][i])
    time.sleep(1)
