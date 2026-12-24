"""Binance futures book depth at the start of the day: only the first 4.5 KB of each daily zip (about 00:00 to 00:14 UTC). `fetch_bd.py step offset`.
Coins: the 120 most traded of the last 30 days on that date, dead ones included. One file a date."""
import http.client, struct, sys, time, urllib.parse, zlib
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from base import D, Pan
O = D / "bd"; O.mkdir(exist_ok=True); P = Pan("2023-01-01"); U = P.uni(120, min_qv=1e6, age=30); C = None; N = 4500
def head(sym, day):
    global C
    for k in range(6):
        try:
            if C is None: C = http.client.HTTPSConnection("data.binance.vision", timeout=30)
            q = urllib.parse.quote(sym); C.request("GET", f"/data/futures/um/daily/bookDepth/{q}/{q}-bookDepth-{day}.zip", headers={"Range": f"bytes=0-{N-1}", "User-Agent": "paper-research-reader"}); r = C.getresponse(); b = r.read()
            if r.status == 404: return None
            if r.status in (200, 206): break
            time.sleep(5 * (k + 1))
        except (OSError, http.client.HTTPException): C = None; time.sleep(5 * (k + 1))
    else: raise SystemExit("gave up")
    a, e = struct.unpack("<HH", b[26:30]); L = zlib.decompressobj(-15).decompress(b[30 + a + e:]).decode("ascii", "ignore").split("\n")[1:-1]
    x = [l.split(",") for l in L]; x = [q for q in x if len(q) == 4]
    if not x: return None
    d = pd.DataFrame(x, columns=["t", "p", "q", "n"]); d["p"] = d.p.astype(float); d["n"] = pd.to_numeric(d.n, errors="coerce")
    g = d.groupby("p").n.mean(); return dict(first=d.t.iloc[0][11:], last=d.t.iloc[-1][11:], snaps=d.t.nunique(), **{f"b{abs(k):g}" if k < 0 else f"a{k:g}": v for k, v in g.items()})
step, off = int(sys.argv[1]), int(sys.argv[2]); t0 = time.time(); n = 0
for i in range(off, len(P.idx), step):
    day = str(P.idx[i].date()); f = O / f"{day}.parquet"
    if f.exists(): continue
    r = []
    for j in np.flatnonzero(U[i]):
        h = head(P.cols[j], day); n += 1
        if h: r.append(dict(sym=P.cols[j], **h))
        time.sleep(.05)
    pd.DataFrame(r).to_parquet(f)
    if i % 5 == 0: print(day, len(r), "of", int(U[i].sum()), n, "requests", round(time.time() - t0), "s", flush=True)
print("done", flush=True)
