"""ES and NQ minutes 2017-2026 on a New York grid: bar k opens at 09:20 + k minutes, k = 0..399, open prices and the last close. -> data/fut.npz"""
import duckdb, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; RAW = Path(__file__).resolve().parents[4] / "data/cache/lit_amd/raw"; out = {}
for s in ("ES", "NQ"):
    q = duckdb.sql(f"select time, open, close from '{RAW}/{s}_1m_*.parquet' where extract(hour from time at time zone 'UTC') between 13 and 21").df()
    et = pd.to_datetime(q.time, utc=True).dt.tz_convert("America/New_York"); k = et.dt.hour * 60 + et.dt.minute - 560; ok = (k >= 0) & (k < 400); q, et, k = q[ok], et[ok], k[ok]
    d = et.dt.tz_localize(None).values.astype("datetime64[D]"); u, i = np.unique(d, return_inverse=True); O = np.full((len(u), 400), np.nan, "float32"); C = O.copy(); O[i, k.values] = q.open.values; C[i, k.values] = q.close.values
    C = pd.DataFrame(C).ffill(axis=1).values; O = np.where(np.isnan(O), np.concatenate([np.full((len(u), 1), np.nan), C[:, :-1]], 1), O); out[s + "_d"] = u; out[s + "_o"] = O.astype("float32"); out[s + "_c"] = C.astype("float32")
np.savez(D / "fut.npz", **out); print({k: v.shape for k, v in out.items()}, out["ES_d"][-1])
