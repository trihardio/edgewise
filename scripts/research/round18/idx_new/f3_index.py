"""LQ45 / IDX30 / IDX80 evaluation announcements from the exchange -> cache/index_lists.json. Announcements before 2025 only until FREEZE."""
import io, json, re, sys, zipfile, pathlib
from get import raw, js
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "round8/scout-idx-events"))
from xlsx_min import read_xlsx
out = []
for t in ("LQ45", "IDX30", "IDX80"):
    for y in range(2018, 2025):
        try: L = js(f"/secondary/get/StockData/GetStockUploader?typeIndex={t}&year={y}&table=stockIndex&locale=id").get("Results", [])
        except Exception as e: print(t, y, repr(e)[:80]); continue
        for x in L:
            r = dict(type=t, announce=x["Date"][:10], desc=x["Description"], url=x["AttachmentUrl"], files={})
            try:
                z = zipfile.ZipFile(io.BytesIO(raw(x["AttachmentUrl"])))
                for n in z.namelist():
                    if n.lower().endswith(".xlsx"):
                        r["files"][n] = read_xlsx(z.read(n))
                    else: r["files"][n] = None
            except Exception as e: r["err"] = repr(e)[:120]
            out.append(r)
        print(t, y, len(L), flush=True)
json.dump(out, open("cache/index_lists.json", "w"))
