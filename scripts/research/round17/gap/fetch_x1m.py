"""One-minute bars of the Binance perp (archive) and the Bybit perp (public API) for x1m_<mode>.csv. Writes cache/x1_<mode>.partNNN, 1440 rows a coin-day."""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from common import H
from fetch1m import one
from fetch_bprem import get

mode = sys.argv[1]
if mode == "sealed":
    assert (H / "FREEZE.md").exists()
C = "po ph pl pc pq".split()


def pair(q):
    s, day = q
    p = one(f"https://data.binance.vision/data/futures/um/daily/klines/{s}/1m/{s}-1m-{day}.zip")
    if p is None or isinstance(p, str):
        return q, "no binance" if p is None else "fail", None
    a, rows = int(pd.Timestamp(day, tz="UTC").timestamp() * 1000), []
    for k in (0, 1):
        r = get("kline", category="linear", symbol=s, interval=1, start=a + k * 43200000, end=a + (k + 1) * 43200000 - 1, limit=1000)
        if r is None:
            return q, "fail", None
        rows += [(int(z[0]), *map(float, (z[1], z[2], z[3], z[4], z[6]))) for z in r]
    if not rows:
        return q, "no bybit", None
    b = pd.DataFrame(rows, columns=["t", "bo", "bh", "bl", "bc", "bq"])
    b.index = pd.to_datetime(b.pop("t"), unit="ms", utc=True)
    i = pd.date_range(day, periods=1440, freq="1min", tz="UTC")
    p = p.set_axis(C, axis=1).reindex(i)
    b = b[~b.index.duplicated()].reindex(i)
    p[~(p.pq > 0)], b[~(b.bq > 0)] = np.nan, np.nan
    return q, "ok", pd.concat([p, b], axis=1).astype("float32").assign(sym=s).reset_index(names="t")


L = pd.read_csv(H / f"x1m_{mode}.csv").astype(str)
if mode == "design":
    assert L.day.max() < "2024-01-01"
log = H / f"cache/x1_{mode}.log.csv"
done = set(map(tuple, pd.read_csv(log)[["sym", "day"]].astype(str).to_numpy())) if log.exists() else set()
todo = [q for q in L[["sym", "day"]].itertuples(index=False, name=None) if q not in done]
for i in range(0, len(todo), 300):
    with ThreadPoolExecutor(6) as ex:
        R = list(ex.map(pair, todo[i:i + 300]))
    X = [o for _, _, o in R if o is not None]
    if X:
        k = len(list((H / "cache").glob(f"x1_{mode}.part*")))
        pd.concat(X, ignore_index=True).to_parquet(H / f"cache/x1_{mode}.part{k:03d}")
    g = pd.DataFrame([(*q, s) for q, s, _ in R], columns=["sym", "day", "status"])
    g[g.status != "fail"].to_csv(log, mode="a", index=False, header=not log.exists())
    print(i + len(R), "of", len(todo), g.status.value_counts().to_dict(), flush=True)
