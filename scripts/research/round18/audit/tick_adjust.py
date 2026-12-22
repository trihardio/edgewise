"""One tick on Yahoo's dividend-adjusted price against one tick on the price that traded (split-adjusted panel, from 2021-11-23)."""
import warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
p = pd.read_parquet(H / "cache/repo/data/cache/brief/idx_daily.parquet")["close"]
tick = np.vectorize(lambda x: 1 if x < 200 else 2 if x < 500 else 5 if x < 2000 else 10 if x < 5000 else 25)
for s in ("idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5"):
    d = pd.read_parquet(H / f"cache/runs/{s}__tick.parquet"); d = d[(d.x == 1) & (d.entry_time >= d.cut) & (d.entry_time >= "2021-11-24")]
    k = pd.MultiIndex.from_arrays([d.entry_time.dt.tz_localize(None).dt.normalize(), d.symbol.str[4:] + ".JK"])
    raw = p.reindex(k).to_numpy(); adj = d.entry.to_numpy(); ok = np.isfinite(raw)
    a, r = tick(adj) / adj, tick(raw) / raw
    dr = 2 * (a - r) * adj / (d.entry - d.stop).to_numpy()
    print(s, "trades", ok.sum(), "| traded/adjusted price median", round(np.median(raw[ok] / adj[ok]), 3), "| tick % adjusted", round(100 * a[ok].mean(), 3), "traded", round(100 * r[ok].mean(), 3), "| overcharge R a trade", round(dr[ok].mean(), 4))
