"""USDA ESMIS archive: weekly text reports as first printed. One slow request at a time. data/raw/<key>/<date>.txt"""
import os, re, sys, time, json, certifi, urllib.request
from pathlib import Path
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
D = Path(__file__).parent / "data/raw"; P = {"broiler": "broiler-hatchery", "prog": "crop-progress"}; B = "https://esmis.nal.usda.gov"
def g(u, n=4):
    for k in range(n):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read(); time.sleep(.4); return b
        except Exception as e:
            if getattr(e, "code", 0) == 404 or k == n - 1: raise
            time.sleep(4 * (k + 1))
for key in sys.argv[1:] or P:
    d = D / key; d.mkdir(parents=True, exist_ok=True); L = d / "list.json"
    if L.exists(): files = json.loads(L.read_text())
    else:
        files = {}
        for pg in range(400):
            t = g(f"{B}/publication/{P[key]}?page={pg}").decode("utf8", "ignore")
            n0 = len(files); row = re.findall(r'<tr.*?</tr>', t, re.S); got = 0        # one table row per release: its date, then its files
            for r in row:
                m = re.search(r'(\d{4}-\d\d-\d\d)', r); f = re.findall(r'href="([^"]*release-files[^"]*\.txt)"', r, re.I)
                if m: got += 1
                if m and f: files[m[1]] = f
            if pg == 0: print(len(row), len(files), list(files.items())[:2], flush=True)
            if len(files) == n0 and pg > 2 and min(files) < "1996": break      # past the last page the site shows the first again
        L.write_text(json.dumps(files))
    print(key, len(files), min(files, default=0), max(files, default=0), flush=True); bad = 0
    for i, (dt, fs) in enumerate(sorted(files.items())[::-1][::4 if key == "broiler" else 1]):      # each hatchery report prints six weeks
        o = d / f"{dt}.txt"
        if o.exists(): continue
        try: b = b"\n".join(g(B + f if f.startswith("/") else f) for f in fs[:3]); o.with_suffix(".p").write_bytes(b); o.with_suffix(".p").replace(o)
        except Exception as e: bad += 1; print(dt, repr(e)[:80], flush=True)
        if i % 200 == 0: print(key, i, flush=True)
    print(key, "failed", bad, flush=True)
