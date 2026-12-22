"""Public copies on Hugging Face of SEC data: Form 4 point-in-time rows (ZipLime), fails-to-deliver with prices (XOOMAR), Yahoo daily prices (defeatbeta). www.sec.gov itself refuses undeclared scripts, so it is not used."""
import json, sys, urllib.request
from pathlib import Path
D = Path(__file__).parent / "data"; H = {"User-Agent": "research-client/1.0"}
def tree(d, path):
    out, u = [], f"https://huggingface.co/api/datasets/{d}/tree/main/{path}?recursive=true"
    while u:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60); out += json.loads(r.read())
        l = r.headers.get("Link") or ""; u = l.split("<")[1].split(">")[0] if 'rel="next"' in l else None
    return [(x["path"], x["size"]) for x in out if x["type"] == "file"]
def pull(d, p, to, size):
    if to.exists() and to.stat().st_size == size: return
    to.parent.mkdir(parents=True, exist_ok=True); t = to.with_suffix(".part")
    with urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/datasets/{d}/resolve/main/{p}", headers=H), timeout=120) as r, open(t, "wb") as f:
        while b := r.read(1 << 20): f.write(b)
    t.rename(to)
for d, path in (("ZipLime/insider-trading", "data/pit"), ("ZipLime/insider-trading", "data/owners"), ("defeatbeta/yahoo-finance-data", "data/US"), ("XOOMAR/sec-fails-to-deliver", "")):
    fs = [(p, s) for p, s in tree(d, path) if p.endswith((".parquet", ".csv")) and (d[0] != "d" or p.split("/")[-1] in ("stock_prices.parquet", "stock_split_events.parquet", "stock_dividend_events.parquet", "stock_profile.parquet", "stock_shares_outstanding.parquet"))]
    print(d, path, len(fs), "files", sum(s for _, s in fs) / 1e6, "MB", flush=True)
    for p, s in fs: pull(d, p, D / d.split("/")[0] / p, s)
    print("done", flush=True)
