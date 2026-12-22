"""Perp 1d monthly archives, 2020-01..2026-11: number of trades a day (average trade size). One parquet per coin in data/perp_n."""
import io, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from lib import *
out = HERE / "data/perp_n"; out.mkdir(exist_ok=True)
c = pd.read_parquet(R17 / "close.parquet"); u = pd.read_parquet(HERE / "data/long.parquet", columns=["s"])["s"].unique()
cols = [k for k in c if k.startswith("binance:")]


def one(sym, m):
    q = urllib.parse.quote(sym)
    url = f"https://data.binance.vision/data/futures/um/monthly/klines/{q}/1d/{q}-1d-{m}.zip"
    for _ in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=30).read()))
            d = pd.read_csv(z.open(z.namelist()[0]), header=None)
            d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float)
            return pd.Series(d[8].to_numpy(), pd.to_datetime(d[0].to_numpy(), unit="ms", utc=True))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            pass
    return "err"


def coin(key):
    sym = key.split(":")[1]; p = out / f"{sym}.parquet"
    if p.exists():
        return
    t = c[key].dropna().index
    got = [one(sym, m) for m in pd.period_range(t[0].tz_localize(None), t[-1].tz_localize(None), freq="M").astype(str)]
    if any(isinstance(x, str) for x in got):
        print("ERR", sym, flush=True); return
    got = [x for x in got if x is not None]
    if got:
        pd.concat(got).to_frame("n").to_parquet(p)


import urllib.parse
with ThreadPoolExecutor(24) as ex:
    list(ex.map(coin, [cols[i] for i in u]))
print("done", len(list(out.glob("*.parquet"))), "of", len(u))
