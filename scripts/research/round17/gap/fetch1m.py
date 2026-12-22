"""One-minute bars of both legs for a list of coin-days (Binance public archive). Usage: fetch1m.py <list.csv with sym,day,kind> <out.parquet>
Skips coin-days already in the output. Prices in perp units (spot x 1000 where the perp is per 1000)."""
import io
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from common import H

BV = H.parents[3] / "data/cache/binance_vision"
PRE = {"1000000": 1e6, "10000": 1e4, "1000": 1e3, "1M": 1e6}


def spot_name(sym):
    if (BV / "spot_1h" / f"{sym}.parquet").exists():
        return sym, 1.0
    for p, m in PRE.items():
        if sym.startswith(p) and (BV / "spot_1h" / f"{sym[len(p):]}.parquet").exists():
            return sym[len(p):], m


def one(url):
    for _ in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=30).read()))
            d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7], dtype=str)
            d = d[d[0].str.isdigit()].astype(float)
            t = d[0].to_numpy()
            d.index = pd.to_datetime(np.where(t > 1e14, t / 1000, t).astype("int64"), unit="ms", utc=True)
            return d[[1, 2, 3, 4, 7]].astype("float32")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:  # noqa: BLE001
            pass
    return "fail"


def pair(q):
    s, m = spot_name(q[0])
    b = "https://data.binance.vision/data/"
    p = one(f"{b}futures/um/daily/klines/{q[0]}/1m/{q[0]}-1m-{q[1]}.zip")
    if p is None or isinstance(p, str):
        return q, p, None
    x = one(f"{b}spot/daily/klines/{s}/1m/{s}-1m-{q[1]}.zip")
    if x is None or isinstance(x, str):
        return q, x, None
    i = pd.date_range(q[1], periods=1440, freq="1min", tz="UTC")
    p, x = p.reindex(i), x.reindex(i)
    p[~(p[7] > 0)], x[~(x[7] > 0)] = np.nan, np.nan
    o = pd.DataFrame(dict(po=p[1], ph=p[2], pl=p[3], pc=p[4], pq=p[7], so=x[1] * m, sh=x[2] * m, sl=x[3] * m, sc=x[4] * m, sq=x[7])).astype("float32")
    return q, "ok", o.assign(sym=q[0]).reset_index(names="t")


if __name__ == "__main__":
    L, out = pd.read_csv(sys.argv[1]), Path(sys.argv[2])
    if not (H / "FREEZE.md").exists():
        assert L.day.max() < "2024-01-01", "sealed"
    log = out.with_suffix(".log.csv")
    done = set(map(tuple, pd.read_csv(log)[["sym", "day"]].astype(str).to_numpy())) if log.exists() else set()
    todo = [q for q in L[["sym", "day"]].astype(str).drop_duplicates().itertuples(index=False, name=None) if q not in done]
    for i in range(0, len(todo), 300):
        with ThreadPoolExecutor(6) as ex:
            R = list(ex.map(pair, todo[i:i + 300]))
        X = [o for _, _, o in R if o is not None]
        if X:
            n = len(list(out.parent.glob(out.stem + ".part*")))
            pd.concat(X, ignore_index=True).to_parquet(out.parent / f"{out.stem}.part{n:03d}")
        g = pd.DataFrame([(*q, "missing" if s is None else s) for q, s, _ in R], columns=["sym", "day", "status"])
        g[g.status != "fail"].to_csv(log, mode="a", index=False, header=not log.exists())
        print(i + len(R), "of", len(todo), g.status.value_counts().to_dict(), flush=True)
