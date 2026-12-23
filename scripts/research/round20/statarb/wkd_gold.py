"""Does the weekend mechanism hold over more years? PAXG (gold token) on Binance spot since 2020: gold is shut from Friday 21-22:00 to Sunday 22-23:00 UTC."""
import concurrent.futures as cf, io, zipfile
from core import *
from fetch_spot import get, ls
S = "PAXGUSDT"; f = D/f"fx1h/{S}.parquet"
if not f.exists():
    def one(k): z = zipfile.ZipFile(io.BytesIO(get("https://data.binance.vision/"+k))); x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7]); return x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
    ks = [k for k in ls(f"data/spot/monthly/klines/{S}/1h/", "Key") if k.endswith(".zip")]
    with cf.ThreadPoolExecutor(6) as ex: x = pd.concat(ex.map(one, ks))
    x.columns = list("tohlcv"); t = x.pop("t"); x.index = pd.to_datetime(np.where(t > 1e14, t/1000, t), unit="ms", utc=True); x.sort_index().to_parquet(f)
x = pd.read_parquet(f); x = x[~x.index.duplicated()].asfreq("h"); o, c = x.o, x.c; print(x.index[0], x.index[-1], "flat bars by year", (x.h == x.l).groupby(x.index.year).mean().round(3).to_dict())
fri = [t for t in x.index if t.dayofweek == 4 and t.hour == 22]
for thr in (.004, .006, .01, .015):
    for ex in (49, 58):    # Sunday 23:00, Monday 08:00
        R = []
        for t in fri:
            a = o.get(t, np.nan)
            for h in range(4, 46):
                s = c.get(t+pd.Timedelta(hours=h-1), np.nan)/a-1
                if np.isfinite(s) and abs(s) >= thr:
                    p, q = o.get(t+pd.Timedelta(hours=h), np.nan), o.get(t+pd.Timedelta(hours=ex), np.nan)
                    if np.isfinite(p) and np.isfinite(q): R.append((t.year, -np.sign(s)*(q/p-1)-.003))
                    break
        r = pd.DataFrame(R, columns=["y", "r"]); log_ = f"n {len(r)} mean {r.r.mean()*1e4:.0f}bp t {r.r.mean()/r.r.std()*len(r)**.5:.1f} win {(r.r > 0).mean()*100:.0f}%"; print(f"moved {thr*100:.1f}%, out {'Sun 23' if ex == 49 else 'Mon 08'}:", log_, r.groupby("y").r.agg(["size", "mean"]).assign(mean=lambda z: (z["mean"]*1e4).round())["mean"].to_dict(), r.groupby("y").size().to_dict())
