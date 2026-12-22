"""After both sealed reads: what dominance and the shock events looked like before and during December 2026 (Flow Book -2.29%, round 17 december.py).
Hourly bars 2026-11-30 24:00 to 12-20 from Binance Vision daily files for the coins in the last top-80 list. Description only, nothing is chosen here."""
import io, time, zipfile, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import events as V
H = V.H; K = H / "cache/dec"; K.mkdir(exist_ok=True)
M = V.Mkt("sealed"); keep = M.idx >= "2026-07-01"; last = M.top[-1].copy(); last[M.btc] = True; js = [j for j in np.flatnonzero(last) if M.cols[j].startswith("binance:")]


def one(a):
    s, d = a; p = K / f"{s}-{d}.parquet"
    if not p.exists():
        for k in range(6):
            try:
                with urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/klines/{urllib.parse.quote(s)}/1h/{urllib.parse.quote(s)}-1h-{d}.zip", timeout=30) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
                break
            except urllib.error.HTTPError as e:
                if e.code == 404: return None
                raise
            except OSError:
                if k == 5: raise
                time.sleep(2 * (k + 1))
        x = pd.read_csv(z.open(z.namelist()[0]), header=0, usecols=[0, 1, 2, 3, 4, 7], names=["t", "open", "high", "low", "close", "q"]); x["t"] = pd.to_datetime(x.t, unit="ms", utc=True); x.to_parquet(p)
    return pd.read_parquet(p).assign(s=s)


days = [str(d.date()) for d in pd.date_range("2026-12-01", "2026-12-20")]
with ThreadPoolExecutor(5) as ex: X = pd.concat([x for x in ex.map(one, [(M.cols[j].split(":")[1], d) for j in js for d in days]) if x is not None])
c = pd.concat([pd.DataFrame(M.c[keep][:, js], M.idx[keep], [M.cols[j].split(":")[1] for j in js]), X.pivot(index="t", columns="s", values="close")]).astype(float)
print("coins", c.shape[1], "last bar", c.index[-1], "duplicates", c.index.duplicated().sum())
btc = c.BTCUSDT; alt = c.drop(columns="BTCUSDT"); r24 = btc / btc.shift(24) - 1; a24 = (alt / alt.shift(24) - 1).mean(axis=1); d = r24 - a24
z = d / d.rolling(2160, min_periods=720).std().shift(24)
for n in (1, 7, 30, 90):
    t = pd.Timestamp("2026-11-30 23:00", tz="UTC"); dd = d[d.index.hour == 23]; past = dd.rolling(n).sum(); v = past[t]
    print(f"dominance {n}d at 1 December: {v*100:+.1f}% (percentile {(past.dropna() < v).mean()*100:.0f} since July)")
w = slice("2026-12-01", None); day = lambda s: s[s.index.hour == 23][w]  # noqa: E731
print(f"December 1-20: BTC {(btc.iloc[-1]/btc[:'2026-11-30'].iloc[-1]-1)*100:+.1f}%, alts (sum of daily means) {day(a24).sum()*100:+.1f}%, days alts beat BTC {(day(d) < 0).sum()} of {len(day(d))}")
print("dominance shocks above 2.5 or below -2.5 in December:", [str(i) for i in z[w][V.fresh((z[w].abs() > 2.5).to_numpy())].index][:8])
E = V.market(M); print({k: [str(M.idx[i])[:13] for i in v if M.idx[i] >= pd.Timestamp("2026-11-15", tz="UTC")] for k, v in E.items() if k in ("LIQ", "DOM+", "DOM-")})
