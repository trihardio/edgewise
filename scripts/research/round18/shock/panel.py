"""Hourly panel of every coin the Flow Book ever holds or that reached the daily top 80. panel.py design|sealed -> cache/h_<mode>.npz"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H.parents[1] / "round17"), str(H.parents[1] / "round16/p2_data")]
CUT = {"design": pd.Timestamp("2024-01-01", tz="UTC"), "sealed": None}

def book(mode):
    import audit_book as A, book as K
    B = K.Book(seal=CUT[mode])
    return B, A.ens(B)

if __name__ == "__main__":
    import importlib.util
    sp = importlib.util.spec_from_file_location("p2panel", H.parents[1] / "round16/p2_data/panel.py"); pp = importlib.util.module_from_spec(sp); sp.loader.exec_module(pp)
    mode = sys.argv[1]
    if mode == "sealed": assert (H / "FREEZE.md").exists()
    B, W = book(mode)
    top = (B.med.rank(axis=1, ascending=False) <= 80) & (B.med >= 2e6) & (B.F["age"] >= 30)
    cols = [c for c in W.columns if (W[c] != 0).any() or top[c].any()]
    idx = pd.date_range(W.index[0], W.index[-1] + pd.Timedelta(hours=23), freq="h")
    out = {k: np.full((len(idx), len(cols)), np.nan, np.float32) for k in ("open", "high", "low", "close", "quote_volume", "taker")}
    for j, c in enumerate(cols):
        ex, s = c.split(":")
        d = pp.load(s, "1h", ex)
        if CUT[mode] is not None: d = d[d.index < CUT[mode]]
        i = idx.get_indexer(d.index); ok = i >= 0
        for k in out: out[k][i[ok], j] = d[k].to_numpy(np.float32)[ok] if k in d else np.nan
    np.savez(H / f"cache/h_{mode}.npz", cols=np.array(cols), idx=idx.as_unit("ns").asi8, **out)
    W[cols].to_parquet(H / f"cache/W_{mode}.parquet"); top[cols].to_parquet(H / f"cache/top_{mode}.parquet")
    print(mode, len(cols), "coins", idx[0], idx[-1], "gross mean", W.abs().sum(axis=1)["2020-09":].mean())
