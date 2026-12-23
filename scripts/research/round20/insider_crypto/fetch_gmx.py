"""Every GMX v2 position change over $10,000, all accounts, oldest first (dead accounts included). Resumes per part.

Usage: fetch_gmx.py arbitrum avalanche
"""
import sys, time
from pathlib import Path

import pandas as pd

from gq import gq

DATA = Path(__file__).parent / "data" / "gmx"
DATA.mkdir(parents=True, exist_ok=True)
Q = """{ positionChanges(limit:%d, orderBy:timestamp_ASC, where:{timestamp_gte:%d, sizeDeltaUsd_gt:"10000000000000000000000000000000000"}){
 t:timestamp a:account m:market c:collateralToken l:isLong s:sizeInUsd p:basePnlUsd } }"""
LIM = 1000  # the server refuses more


def rows(net, since):
    r = gq(Q % (LIM, since), net)["positionChanges"]
    d = pd.DataFrame(r)
    if len(d):
        for c in ("s", "p"):
            d[c] = (d[c].astype(str).str[:-24].replace({"": "0", "-": "0"}).astype(float) / 1e6)
    return d


for net in sys.argv[1:]:
    parts = sorted(DATA.glob(f"{net}_*.parquet"))
    since = int(pd.read_parquet(parts[-1], columns=["t"]).t.max()) + 1 if parts else 0
    buf, k, more = [], len(parts), True
    while more:
        d = rows(net, since)
        more = len(d) == LIM
        if more:
            last = d.t.iloc[-1]
            d = d[d.t < last]  # the last second may be cut: read it again next page
            since = int(last)
        buf.append(d)
        if len(buf) == 100 or not more:
            b = pd.concat(buf)
            if len(b):
                f = DATA / f"{net}_{k:04d}.parquet"
                b.to_parquet(f.with_suffix(".part"))
                f.with_suffix(".part").rename(f)
                print(net, k, len(b), pd.Timestamp(int(b.t.max()), unit="s"), flush=True)
            buf, k = [], k + 1
        time.sleep(0.2)
print("done", flush=True)
