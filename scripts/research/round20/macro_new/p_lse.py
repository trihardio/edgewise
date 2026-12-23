import sys, time, json
from lemma.data import lse
c = lse.client()
for r in ("ID", "BR", None):
    try:
        t = time.time(); x = c.economic_calendar(r, event=None, start="2023-01-01", end="2023-02-15"); print(r, len(x), round(time.time() - t, 1), {i["region_code"] for i in x}); print(json.dumps(x[len(x) // 2])[:330])
    except Exception as e: print(r, repr(e)[:200])
for s in ("CRUDEOIL", "NATGAS", "CORN", "SOYBEANS", "COFFEE", "COCOA", "PALMOIL"):
    try: e = c.estimate("futures", s, "5m", "2019-01-01", "2019-12-31"); print(s, {k: e[k] for k in e if "row" in k or "byte" in k or k == "basis"})
    except Exception as ex: print(s, repr(ex)[:150])
try: print([ (i.get("symbol"), i.get("start") or i.get("first")) for i in c.symbols("futures")][:60])
except Exception as e: print(repr(e)[:200]); print([a for a in dir(c) if a[0] != "_"])
