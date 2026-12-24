"""Every quarterly and annual report idx.id lists (report years 2019-2026) with the upload time of each attachment. One request each 1.2 s."""
import json, pathlib, time, urllib.request
import pandas as pd
D = pathlib.Path(__file__).parent / "data"; D.mkdir(exist_ok=True)
U = "https://www.idx.id/primary/ListedCompany/GetFinancialReport?indexFrom={i}&pageSize=100&year={y}&reportType=rdf&EmitenType=s&periode={p}&kodeEmiten=&SortColumn=KodeEmiten&SortOrder=asc"
def js(u):
    time.sleep(1.2)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read())
rows = []
for y in range(2019, 2027):
    for p in ("tw1", "tw2", "tw3", "audit"):
        i, tot = 1, 1
        while (i - 1) * 100 < tot:
            r = js(U.format(i=i, y=y, p=p)); tot = r["ResultCount"]; i += 1
            if not r["Results"]: break
            for e in r["Results"]:
                for a in e["Attachments"]: rows.append((e["KodeEmiten"].strip(), y, p, e["File_Modified"], a["File_Name"], a["File_Modified"], a["File_Size"], a["File_Path"]))
        print(y, p, tot, len(rows), flush=True)
d = pd.DataFrame(rows, columns="code year per rep_time name time size path".split())
d["rep_time"] = pd.to_datetime(d.rep_time, format="ISO8601"); d["time"] = pd.to_datetime(d.time, format="ISO8601")
d.to_parquet(D / "list.tmp"); (D / "list.tmp").rename(D / "list.parquet")
