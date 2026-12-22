"""Spot 1h bars for 2026-11-28..30 (the shared cache stops on 11-27), Binance public archive. Writes cache/spot_tail.parquet."""
import io, urllib.request, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
BV = H.parents[3] / "data/cache/binance_vision"

def kl(url):
    for _ in range(3):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=20).read()))
            d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7], names=list("tohlcvxqabde"), dtype=str)
            d = d[d.t.str.isdigit()].astype(float)
            t = d.t.to_numpy(); d["t"] = pd.to_datetime(np.where(t > 1e14, t / 1000, t).astype("int64"), unit="ms", utc=True)
            return d
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
    return "fail"

if __name__ == "__main__":
    S = [f.stem for f in (BV / "spot_1h").glob("*.parquet") if pd.read_parquet(f, columns=[]).index.max() >= pd.Timestamp("2026-11-27 20:00", tz="UTC")]
    Q = [(s, d) for s in S for d in ("2026-11-28", "2026-11-29", "2026-11-30")]
    with ThreadPoolExecutor(8) as ex:
        R = list(ex.map(lambda q: kl(f"https://data.binance.vision/data/spot/daily/klines/{q[0]}/1h/{q[0]}-1h-{q[1]}.zip"), Q))
    X = [d.assign(sym=q[0]) for q, d in zip(Q, R) if isinstance(d, pd.DataFrame)]
    pd.concat(X, ignore_index=True).to_parquet(H / "cache/spot_tail.parquet")
    print(len(S), "symbols", len(Q), "days, got", len(X), "fail", sum(isinstance(r, str) for r in R), "404", sum(r is None for r in R))
