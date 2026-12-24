"""Do report files with machine-readable numbers exist before 2019?"""
import json, time, urllib.request
U = "https://www.idx.id/primary/ListedCompany/GetFinancialReport?indexFrom=1&pageSize=20&year={y}&reportType=rdf&EmitenType=s&periode={p}&kodeEmiten=&SortColumn=KodeEmiten&SortOrder=asc"
for y in range(2010, 2020):
    for p in ("tw2", "audit"):
        time.sleep(1.2)
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(U.format(y=y, p=p), headers={"User-Agent": "paper-research-reader"}), timeout=60).read())
        except Exception as e: print(y, p, type(e).__name__, str(e)[:80]); continue
        a = [x for e in r["Results"] for x in e["Attachments"]]; n = [x["File_Name"].lower() for x in a]; print(y, p, "reports", r["ResultCount"], "attachments", len(a), "instance", sum(x == "instance.zip" for x in n), "xlsx", sum(x.endswith(("xlsx", "xls")) for x in n), "times", sorted(x["File_Modified"][:10] for x in a)[::max(len(a) // 3, 1)][:4], n[:3])
