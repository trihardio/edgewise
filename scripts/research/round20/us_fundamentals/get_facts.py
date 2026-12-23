"""SEC company facts, one parquet per us-gaap concept, public copy on Hugging Face (DenyTranDFW/edgar_xbrl_companyfacts). Usage: get_facts.py list | Concept ..."""
import json, sys, time, urllib.request
from pathlib import Path
D = Path(__file__).parent / "data"; H = {"User-Agent": "paper-research-reader"}; DS = "DenyTranDFW/edgar_xbrl_companyfacts"
def tree():
    f = D / "tree.json"
    if f.exists(): return json.loads(f.read_text())
    out, u = [], f"https://huggingface.co/api/datasets/{DS}/tree/main?recursive=true&limit=1000"
    while u:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90); out += [(x["path"], x["size"]) for x in json.loads(r.read()) if x["type"] == "file"]
        l = r.headers.get("Link") or ""; u = l.split("<")[1].split(">")[0] if 'rel="next"' in l else None; time.sleep(.5)
    f.write_text(json.dumps(out)); return out
t = tree()
if sys.argv[1] == "list":
    print(len(t), sum(s for _, s in t) / 1e9, "GB"); print(t[:3])
    print([(p.split("/")[-1][:-8], round(s / 1e6)) for p, s in sorted(t, key=lambda x: -x[1])[:60]]); sys.exit()
for w in sys.argv[1:]:
    m = [(p, s) for p, s in t if p.split("/")[-1] == w + ".parquet"]
    if not m: print("missing", w); continue
    p, s = m[0]; to = D / "facts" / f"{w}.parquet"; to.parent.mkdir(exist_ok=True)
    if to.exists() and to.stat().st_size == s: continue
    with urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/datasets/{DS}/resolve/main/{urllib.request.quote(p)}", headers=H), timeout=300) as r, open(str(to) + ".part", "wb") as f:
        while b := r.read(1 << 20): f.write(b)
    Path(str(to) + ".part").rename(to); print("ok", w, round(s / 1e6, 1), flush=True)
