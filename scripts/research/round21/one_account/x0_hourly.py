"""Hourly price, volume and funding of every Binance coin perp (dead ones in), 2020-01 to 2026-11, as memory maps in data/h_*.npy, and the 4-hour grid of step returns after funding."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; P = ME.parents[1] / "round16/p2_data"; D = ME / "data"
T = pd.date_range("2020-01-01", "2026-11-30 23:00", freq="h", tz="UTC")
if __name__ == "__main__":
    S = sorted(f.stem for f in (P / "binance/1h").glob("*.parquet")); K = ("open", "high", "low", "close", "qv", "fund")
    out = {k: np.lib.format.open_memmap(D / f"h_{k}.npy", "w+", np.float32, (len(S), len(T))) for k in K}          # one coin per row: written and read coin by coin
    for j, s in enumerate(S):
        d = pd.read_parquet(P / f"binance/1h/{s}.parquet", columns=["open", "high", "low", "close", "quote_volume"]); tr = d.index[d.quote_volume > 0]; d = d.loc[tr[0]:tr[-1]].reindex(T)
        for k, c in zip(K, d.columns): out[k][j] = d[c].to_numpy(np.float32)
        f = P / f"binance/funding/{s}.parquet"; r = None
        if f.exists(): r = pd.read_parquet(f).rate; r.index = r.index.floor("h"); r = r.groupby(level=0).sum().reindex(T).fillna(0)
        out["fund"][j] = 0 if r is None else r.to_numpy(np.float32)
    pd.Series(S).to_csv(D / "syms.csv", index=False, header=["s"])
    o = np.asarray(out["open"][:, ::4], float).T; ff = pd.DataFrame(o).ffill().to_numpy(); r = np.vstack([ff[1:] / ff[:-1] - 1, np.zeros(o.shape[1])]); cs = np.hstack([np.zeros((len(S), 1)), np.cumsum(np.nan_to_num(out["fund"]).astype(float), 1)]).T
    a = np.arange(len(o)) * 4; f4 = cs[np.minimum(a + 5, len(T))] - cs[np.minimum(a + 1, len(T))]        # funding settled in (t, t+4h]
    np.savez(D / "g4.npz", ret=np.nan_to_num(r).astype(np.float32), fund=f4.astype(np.float32), live=np.isfinite(o), syms=np.array(S), t0="2020-01-01"); print(len(S), o.shape, "zero opens", int((o == 0).sum()), "steps over +100%", int((r > 1).sum()))
