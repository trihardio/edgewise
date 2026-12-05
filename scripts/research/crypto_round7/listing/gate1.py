"""Age as a gate on the parents (TRAINING trades only): Donchian v3, Crash Rebound v2. Real-engine trades, age at entry."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import lib, engine_runs, sim
P = sim.Panel()
key = pd.DataFrame({"sym": P.sym, "day": P.day, "age": P.age, "age_p": P.age_p, "seg": P.seg})
key["pk"] = list(zip(key.sym, key.day))
idx = {k: i for i, k in enumerate(key.pk)}
coins = sorted(lib.listings()["sym"])
TR = pd.Timestamp("2022-06-01", tz="UTC")   # 126-day gap is not needed for entry bucketing, training entries to 2022-06-30 minus 30d
epoch = pd.Timestamp("1970-01-01", tz="UTC")
for name in ("crypto-crash-rebound-v2", "crypto-trend-donchian-v3"):
    t = engine_runs.all_trades(f"strategies/{name}.yaml", coins)
    t = t[~t.x2].copy()
    t["day"] = (t.entry_time.dt.floor("D") - epoch).dt.days
    t["age"] = [key.age.iloc[idx[(s, d)]] if (s, d) in idx else np.nan for s, d in zip(t.symbol, t.day)]
    t["age_p"] = [key.age_p.iloc[idx[(s, d)]] if (s, d) in idx else np.nan for s, d in zip(t.symbol, t.day)]
    t = t[t.entry_time < TR]
    print(f"== {name}: training trades {len(t)}; age missing {t.age.isna().sum()}")
    for col, bins in (("age", [0, 30, 60, 120, 240, 480, 5000]), ("age_p", [-1e9, 0, 30, 90, 240, 480, 5000])):
        t["b"] = pd.cut(t[col], bins, right=False)
        g = t.groupby("b", observed=True).agg(n=("r", "size"), R=("r", "mean"), win=("r", lambda x: (x > 0).mean()), days=("day", "nunique"))
        print(col); print(g.round(3).T.to_string())
