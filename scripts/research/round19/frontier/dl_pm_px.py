"""Three-hour price path of the first outcome for a sample of markets. Whole events are sampled by a hash of the event id, never by outcome.
The API appends the final price as a row with resolution_seconds 0: that row is the answer, so it is dropped here."""
import json, glob, hashlib, sys, time, collections, pathlib, urllib.request, concurrent.futures as cf
D = pathlib.Path(__file__).parent / "data"; CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
from dl_pm import g
by = collections.defaultdict(list); seen = set()
for f in sorted(glob.glob(str(D / "pm/m_*.jsonl"))):
    for l in open(f, encoding="utf-8"):
        m = json.loads(l)
        if m["id"] in seen or not m.get("clobTokenIds") or len(json.loads(m["clobTokenIds"])) != 2: continue
        seen.add(m["id"]); by[m["endDate"][:7]].append((hashlib.md5(str(m["ev"] or m["id"]).encode()).hexdigest(), m["id"], json.loads(m["clobTokenIds"])[0], bool(m["gameStartTime"])))
todo = []
for k in sorted(by):
    non = sorted(x for x in by[k] if not x[3])[:CAP]; sp = sorted(x for x in by[k] if x[3])[:CAP // 3]; todo += non + sp
print(len(seen), "markets,", len(todo), "sampled", flush=True)
out = D / "pm_px.jsonl"; done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set()
todo = [t for t in todo if t[1] not in done]
def one(t):
    try: h = g(f"https://data-api.polymarket.com/v2/prices-history?token_id={t[2]}&interval=max&bucket_seconds=10800")["data"]
    except RuntimeError as e: return None
    return json.dumps({"id": t[1], "h": [[x["timestamp"], round(x["price"], 4)] for x in h if x["resolution_seconds"]]})
bad = 0
with open(out, "a") as f, cf.ThreadPoolExecutor(10) as ex:
    for i, r in enumerate(ex.map(one, todo)):
        if r is None: bad += 1; continue
        f.write(r + "\n")
        if i % 2000 == 0: f.flush(); print(i, bad, flush=True)
print("done", bad, flush=True)
