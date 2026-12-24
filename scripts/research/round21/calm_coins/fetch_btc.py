"""Binance spot daily bars 2017-07 to 2020-12, every pair quoted in BTC (dead ones stay in the archive). `fetch_btc.py <minutes>`: stops
after that time and goes on where it was at the next run, so it never holds the heavy queue for long. One request at a time."""
import io
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

D = Path(__file__).resolve().parent / "data/spotbtc"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?"
H = {"User-Agent": "paper-research-reader"}


def get(u):
    for a in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read()
        except OSError:
            if a == 4:
                raise
            time.sleep(3 * 2**a)


def ls(prefix, tag):
    out, mk = [], ""
    while True:
        t = get(f"{S3}delimiter=/&prefix={prefix}&marker={mk}").decode()
        out += re.findall(rf"<{tag}>({re.escape(prefix)}[^<]+)</{tag}>", t)
        if "<IsTruncated>true" not in t:
            return out
        mk = re.findall(r"<NextMarker>([^<]+)<", t)[0]


def one(s):
    f = D / f"{s}.parquet"
    ks = [k for k in ls(f"data/spot/monthly/klines/{s}/1d/", "Key") if k.endswith(".zip") and "2017-07" <= k[-11:-4] <= "2020-12"]
    d = []
    for k in ks:
        z = zipfile.ZipFile(io.BytesIO(get("https://data.binance.vision/" + k)))
        x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7])
        d.append(x[pd.to_numeric(x[0], errors="coerce").notna()])
    x = pd.concat(d).astype(float) if d else pd.DataFrame(columns=range(6), dtype=float)
    x.columns = ["t", "open", "high", "low", "close", "qv"]
    x.index = pd.to_datetime(x.pop("t").astype("int64"), unit="ms", utc=True)
    x.to_parquet(D / f"{s}.tmp")
    (D / f"{s}.tmp").rename(f)
    return len(ks)


if __name__ == "__main__":
    t0, n = time.time(), 0
    al = [p.split("/")[-2] for p in ls("data/spot/monthly/klines/", "Prefix")]
    al = [s for s in al if s.endswith("BTC")]
    todo = [s for s in al if not (D / f"{s}.parquet").exists()]
    while todo and time.time() - t0 < 60 * float(sys.argv[1]):
        n += one(todo.pop(0))
    print(len(al), "pairs,", len(todo), "left,", n, "files in", round(time.time() - t0), "s")
