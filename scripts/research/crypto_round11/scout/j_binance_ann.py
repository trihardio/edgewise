"""Scout 2j: Binance announcement catalogs live: which catalogIds exist beyond cached 48/49/161, total counts, newest/oldest, and whether the
cached lists are current. Default client identity; one page each."""
import json
from datetime import datetime, timezone
import probe_lib as P
U = "https://www.binance.com/bapi/composite/v1/public/cms/article/list/query"
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
res = {}
for c in (48, 49, 161, 50, 51, 93, 128, 157, 158, 159, 160, 129, 130):
    r = P.get(U, params={"type": 1, "catalogId": c, "pageNo": 1, "pageSize": 5}, gap=0.5)
    try:
        j = r.json(); d = j["data"]; cats = d.get("catalogs", [])
        art = [a for cat in cats for a in cat.get("articles", [])]
        res[c] = {"status": r.status_code, "catalog": [x.get("catalogName") for x in cats][:2], "total": [x.get("total") for x in cats][:2], "newest": iso(max(a["releaseDate"] for a in art)) if art else None}
    except Exception as e:
        res[c] = {"status": None if r is None else r.status_code, "err": str(e)[:80], "body": (r.text[:100] if r is not None else None)}
    print(c, res[c], flush=True)
(P.OUT / "j_binance_ann.json").write_text(json.dumps(res, indent=1))
