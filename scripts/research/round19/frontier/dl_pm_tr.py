"""All trades of the markets the NO book would have looked at, so fills are prices somebody really got. Markets over $300,000 are skipped here and later filled at the stored price plus a cent."""
import json, sys, pandas as pd, concurrent.futures as cf
from dl_pm import g
from pm_build import D
SRC = sys.argv[1] if len(sys.argv) > 1 else "pm_all"
r = pd.read_parquet(D / f"{SRC}_weekly.parquet"); s = r[(r.p0.between(.02, .65)) & (r.H >= 1) & (r.vol <= 3e5)].id.unique(); c = {}
for f in (D / SRC).glob("m_*.jsonl"):
    for l in open(f):
        if l.strip(): m = json.loads(l); c[m["id"]] = m["conditionId"]
out = D / f"{SRC}_tr.jsonl"; done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set(); todo = [i for i in s if i not in done]; print(len(s), len(todo), flush=True)
def one(i):
    tr, cur = [], ""
    for _ in range(12):
        try: d = g(f"https://data-api.polymarket.com/v2/trades?condition={c[i]}&limit=1000" + (f"&cursor={cur}" if cur else ""))
        except RuntimeError: return None
        tr += [[x["timestamp"], round(x["price"], 4), x["side"][0], x["outcome_index"], round(x["size"], 1), x["proxy_wallet"][:12]] for x in d["data"]]; cur = d["pagination"].get("next_cursor")
        if not cur or not d["pagination"].get("has_more"): break
    return json.dumps({"id": i, "full": not d["pagination"].get("has_more"), "tr": tr})
with open(out, "a") as f, cf.ThreadPoolExecutor(8) as ex:
    for k, x in enumerate(ex.map(one, todo)):
        if x: f.write(x + "\n")
        if k % 1000 == 0: f.flush(); print(k, flush=True)
print("done", flush=True)
