"""Own spot daily panel straight from the raw Binance archive files, plus December 2026 from the public klines endpoint.
Saves data/panel.npz: dates, names, open, close, high, low, qv (float64, NaN where no bar)."""
import json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R = H.parents[3]
sys.path.insert(0, str(R / "scripts/research"))
import crypto_pit_data as P  # noqa: E402  (coin filter only)

def live(s):
    u = f"https://data-api.binance.vision/api/v3/klines?symbol={s}&interval=1d&startTime=1795651200000&limit=60"
    for k in range(5):
        try:
            return json.loads(urllib.request.urlopen(u, timeout=20).read())
        except Exception:
            time.sleep(1 + k)
    return []

raw = {}
for f in sorted((R / "data/cache/binance_vision/spot_1d").glob("*.parquet")):
    raw[f.stem] = pd.read_parquet(f, columns=["open", "high", "low", "close", "quote_volume"])
end = max(d.index[-1] for d in raw.values())
alive = [s for s, d in raw.items() if d.index[-1] == end]
with ThreadPoolExecutor(6) as ex:
    new = dict(zip(alive, ex.map(live, alive)))
fail = [s for s in alive if not new[s]]
print("archive ends", end.date(), "alive", len(alive), "no live data", fail)
cols = {}
for s, d in raw.items():
    if new.get(s):
        x = new[s]
        n = pd.DataFrame([[float(b[i]) for i in (1, 2, 3, 4, 7)] for b in x], columns=d.columns,
                         index=pd.to_datetime([b[0] for b in x], unit="ms", utc=True))
        ov = n.index.intersection(d.index)
        if len(ov) and (n.loc[ov, "close"] / d.loc[ov, "close"] - 1).abs().max() > 1e-6: print("overlap differs", s)
        d = pd.concat([d, n[(n.index > d.index[-1]) & (n.index < pd.Timestamp("2026-12-22", tz="UTC"))]])
    d = d[(d["quote_volume"] > 0) & (d["close"] > 0) & (d["open"] > 0)]
    seg = (d.index.to_series().diff() > pd.Timedelta(days=3)).cumsum().to_numpy()   # reused ticker = new coin
    for g in np.unique(seg):
        cols[s if g == 0 else f"{s}#{g}"] = d[seg == g]
idx = pd.date_range(min(d.index[0] for d in cols.values() if len(d)), pd.Timestamp("2026-12-21", tz="UTC"))
names = sorted(k for k, d in cols.items() if len(d) >= 5)
A = {k: np.column_stack([cols[n][c].reindex(idx).to_numpy(float) for n in names])
     for k, c in zip(("open", "high", "low", "close", "qv"), ("open", "high", "low", "close", "quote_volume"))}
np.savez_compressed(H / "data/panel.npz", dates=idx.strftime("%Y-%m-%d").to_numpy(str), names=np.array(names), **A)
print(A["close"].shape, idx[0].date(), idx[-1].date(), "alive on last day", int(np.isfinite(A["close"][-1]).sum()))
