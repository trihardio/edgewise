"""SGX daily price files (every listed security, closing bid and ask) into one parquet per 100 file ids. Resumes."""
import sys, time, io, requests
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; D = H / "data/sg"; D.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
C = ["date","name","rem","cur","high","low","last","chg","vol","bid","ask","mkt","open","value","code"]
def one(i):
    for n in range(5):
        try:
            r = S.get(f"https://links.sgx.com/1.0.0/securities-historical/{i}/SESprice.dat", timeout=40)
            if r.status_code == 200: break
        except requests.RequestException: pass
        time.sleep(3 * 2**n)
    else: return None
    t = r.content.decode("latin-1")
    if not t[:4].isdigit(): return None
    sep = ";" if ";" in t[:60] else ","
    rows = [[x.strip() for x in l.split(sep)][:15] for l in t.splitlines() if l.count(sep) >= 14]
    return pd.DataFrame(rows, columns=C)
a, b = int(sys.argv[1]), int(sys.argv[2])
for k in range(a, b, 100):
    f = D / f"{k:05d}.parquet"
    if f.exists(): continue
    L, miss = [], []
    for i in range(k, k + 100):
        d = one(i)
        if d is None: miss.append(i)
        else: d["id"] = i; L.append(d)
        time.sleep(.05)
    if L:
        d = pd.concat(L)
        for c in ["high","low","last","chg","vol","bid","ask","open","value"]: d[c] = pd.to_numeric(d[c], errors="coerce").astype("float32" if c not in ("vol","value") else "float64")
        t = D / f"{k:05d}.tmp"; d.to_parquet(t, index=False); t.rename(f)
    print(k, len(L), "missing", miss[:8], d.date.min() if L else "", d.date.max() if L else "", flush=True)
