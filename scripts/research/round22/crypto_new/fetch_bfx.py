"""Bitfinex forced liquidations, every row since July 2019, oldest first between two dates; resumes. `fetch_bfx.py 2022-01-01 2023-12-01`. Public limit is about 3 requests a minute."""
import json, sys, time, urllib.error, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import pandas as pd
O = Path(__file__).resolve().parent / "data/bfx"; O.mkdir(parents=True, exist_ok=True)
BEG, END = (int(pd.Timestamp(a).timestamp() * 1000) for a in sys.argv[1:3]); GAP = 21
fs = sorted(f for f in O.glob("*.parquet") if BEG <= int(f.stem.split("_")[0]) < END); t0 = int(fs[-1].stem.split("_")[1]) + 1 if fs else BEG; buf = []; n = 0
def flush():
    global buf
    if buf:
        x = pd.DataFrame(buf, columns=["id", "t", "sym", "amt", "px", "match", "sold"]).drop_duplicates(); p = O / f"{buf[0][1]}_{t0 - 1}.parquet"; x.to_parquet(p.with_suffix(".tmp")); p.with_suffix(".tmp").rename(p); buf = []
while t0 < END:
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api-pub.bitfinex.com/v2/liquidations/hist?limit=500&start={t0}&sort=1", headers={"User-Agent": "paper-research-reader"}), timeout=40))
    except urllib.error.HTTPError as e:
        print("http", e.code, flush=True); time.sleep(600); continue
    except OSError as e:
        print("net", e, flush=True); time.sleep(30); continue
    if not r: break
    q = [(a[1], a[2], a[4], a[5], a[6], a[8], a[9]) for a in (z[0] for z in r)]; buf += q; last = q[-1][1]
    t0 = last if last > t0 else last + 1                      # the last millisecond may be split over two pages; duplicates are dropped
    n += 1
    if n % 20 == 0: flush(); print(n, pd.Timestamp(t0, unit="ms"), flush=True)
    if len(r) < 500 and last > END - 3 * 864e5: break
    time.sleep(GAP)
flush(); print("done", flush=True)
