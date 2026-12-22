"""1m bars around deep negative funding stamps (Binance archive, one zip a coin-day). Keeps 60 minutes either side of each stamp."""
import io, pathlib, sys, zipfile, concurrent.futures as cf
import pandas as pd, requests
H = pathlib.Path(__file__).parent; OUT = H / "data/m1"; OUT.mkdir(exist_ok=True); s = requests.Session()
x = pd.read_parquet(H / "data/fund_path.parquet"); x = x[(x.qv24 > 1e6) & (x.prev <= -.0075)]
need = set()
for sym, t in zip(x.sym, x.t):
    for d in {(t - pd.Timedelta("65min")).date(), (t + pd.Timedelta("125min")).date()}: need.add((sym, str(d)))
def one(k):
    sym, d = k; f = OUT / f"{sym}_{d}.parquet"
    if f.exists(): return 0
    for n in range(3):
        try:
            r = s.get(f"https://data.binance.vision/data/futures/um/daily/klines/{sym}/1m/{sym}-1m-{d}.zip", timeout=30)
            if r.status_code == 404: return 404
            z = zipfile.ZipFile(io.BytesIO(r.content)); b = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False)
            if str(b.iloc[0, 0]).startswith("open"): b = b.iloc[1:]
            b = b.iloc[:, [0, 1, 2, 3, 4, 7]].astype(float); b.columns = ["t", "o", "h", "l", "c", "qv"]; b["t"] = b.t.astype("int64"); b.to_parquet(f); return 1
        except Exception as e: err = repr(e)[:80]
    return err
print(len(x), "stamps", len(need), "coin-days", flush=True)
with cf.ThreadPoolExecutor(8) as ex: r = list(ex.map(one, sorted(need)))
print(pd.Series(r).value_counts().to_dict())
