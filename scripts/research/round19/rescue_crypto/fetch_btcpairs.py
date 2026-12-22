"""Binance spot ALT/BTC 4h bars 2017-07 to 2020-08, dead pairs included, from the public archive."""
import io, re, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from common import *
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix="
get = lambda u: urllib.request.urlopen(u, timeout=30).read()
def pairs():
    out, mark = [], ""
    while True:
        t = get(S3 + "data/spot/monthly/klines/" + ("&marker=" + mark if mark else "")).decode()
        p = re.findall(r"<Prefix>data/spot/monthly/klines/([^/<]+)/</Prefix>", t); out += p
        if "<IsTruncated>true" not in t: return out
        mark = f"data/spot/monthly/klines/{p[-1]}/"
def one(s):
    f = DATA / "btcpairs" / f"{s}.parquet"
    if f.exists(): return 1
    t = get(S3 + f"data/spot/monthly/klines/{s}/4h/").decode(); parts = []
    for m in sorted(set(re.findall(rf"{s}-4h-(\d{{4}}-\d{{2}})\.zip<", t))):
        if m > "2020-08": continue
        z = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/spot/monthly/klines/{s}/4h/{s}-4h-{m}.zip")))
        parts.append(pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(8)))
    if not parts: return 0
    d = pd.concat(parts); d.index = pd.to_datetime(d[0], unit="ms", utc=True)
    d = d[[1, 2, 3, 4, 5, 7]].set_axis("open high low close volume quote_volume".split(), axis=1).astype(float)
    d[~d.index.duplicated()].sort_index().to_parquet(f); return 1
if __name__ == "__main__":
    (DATA / "btcpairs").mkdir(exist_ok=True); p = [s for s in pairs() if s.endswith("BTC")] + ["BTCUSDT"]
    with ThreadPoolExecutor(12) as ex: r = list(ex.map(one, p))
    print(len(p), sum(r))
