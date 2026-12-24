"""FDA approvals of small companies' own drugs: is the approval the end of the story? Approval dates from openFDA, prices survivor-free."""
import json, re, time, urllib.request
from us import *
f = D / "fda.parquet"
if not f.exists():
    r = []
    for y in range(2010, 2027):
        for sk in (0, 1000):
            u = f"https://api.fda.gov/drug/drugsfda.json?search=application_number:(NDA*+BLA*)+AND+submissions.submission_type:ORIG+AND+submissions.submission_status_date:[{y}0101+TO+{y}1231]&limit=1000&skip={sk}"
            try: x = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read())["results"]
            except urllib.error.HTTPError: break
            for a in x:
                for s in a["submissions"]:
                    if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP" and s["submission_status_date"][:4] == str(y): r.append((a["sponsor_name"], a["application_number"], s["submission_status_date"], s.get("submission_class_code_description", ""), s.get("review_priority", "")))
            time.sleep(2)
            if len(x) < 1000: break
    pd.DataFrame(r, columns="sp app d cls pri".split()).drop_duplicates().to_parquet(f)
a = pd.read_parquet(f); a["d"] = pd.to_datetime(a.d); print("approvals", len(a), a.groupby(a.d.dt.year).size().to_dict())
nm = duckdb.sql(f"select * from '{U}/defeatbeta/data/US/stock_profile.parquet' limit 1").df().columns.tolist(); print(nm[:12])
