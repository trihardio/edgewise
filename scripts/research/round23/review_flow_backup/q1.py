"""Prices, funding and tradable flags for ALL coins the parts hold (round 22's panel plus the coins that never made a monthly top 100)."""
from base import *
import pyarrow.parquet as pq
V, L, T = D.parents[3] / "data/cache/binance_vision", RS / "round20/insider_crypto/data", RS / "round19/trend/data"; J = set(C); want = set()
nv = lambda x: x.set_axis(x.index.tz_convert(None)) if x.index.tz is not None else x
for f, w, c_ in (("round22/coin_books_2/data/miner.npz", "P", "cols"), ("round23/flow_backup/data/nonflow.npz", "raw", "cols"), ("round23/flow_backup/data/gate.npz", "W_J_101", "cols")): z = np.load(RS / f, allow_pickle=True); want |= {str(x).split(":")[-1] for x in z[c_][np.abs(z[w]).sum(0) > 0]}
p = np.load(RS / "round22/coin_books_2/data/panel.npz", allow_pickle=True)["cols"]; z = np.load(RS / "round22/coin_books_2/data/picker.npz", allow_pickle=True)["av"]; want |= {str(x) for x in p[np.abs(z).sum(0) > 0]}
x = pd.read_parquet(RS / "round19/review_ml_crypto/data/V30.parquet").columns; q = np.load(RS / "round19/review_ml_crypto/data/P_AVERAGE.npy"); print("picker columns", list(x[:3]), len(x), "same as the lab's", [str(a).split(":")[-1] for a in x] == [str(a) for a in p]); want |= {str(a).split(":")[-1] for a in x[np.abs(q).sum(0) > 0]}
new = sorted(want - J); print("coins outside the panel", len(new), new[:12]); have = set(pq.ParquetFile(T / "p4_open.parquet").schema_arrow.names); cols = [f"binance:{c}" for c in new if f"binance:{c}" in have]
t4 = nv(pd.read_parquet(T / "p4_open.parquet", columns=cols)).rename(columns=lambda c: c[8:]).reindex(grid); de = pd.read_parquet(L / "dec_open.parquet"); de = nv(de).reindex(grid); f4 = nv(pd.read_parquet(T / "p4_fund.parquet", columns=cols)).rename(columns=lambda c: c[8:]); f4 = f4.groupby((f4.index - pd.Timedelta(hours=4)).floor("D")).sum().reindex(days)
O2, F2, last, lt = {}, {}, [], []
for c in new:
    o = pd.Series(np.nan, grid); l_, t_ = np.nan, pd.NaT; f = V / f"perp_1h/{c}.parquet"
    if f.exists():
        x = nv(pd.read_parquet(f, columns=["open", "close"])); x = x[(x.open > 0) & (x.index >= grid[0])]
        if len(x): o = x.open[x.index.hour % 4 == 0].reindex(grid); t_ = x.index[-1]; l_ = float(x.close.iloc[-1]) if t_ < pd.Timestamp("2026-10-31 20:00") else np.nan
    if c in t4: o = o.combine_first(t4[c].where(t4[c] > 0))
    if c in de: o = o.combine_first(de[c].where(de[c] > 0))
    O2[c] = o; last.append(l_); lt.append(t_); s = [nv(pd.read_parquet(g))["rate"] for a in ("funding_archive", "funding") if (g := V / a / f"{c}.parquet").exists()]; fd = pd.Series(np.nan, days)
    if s: s = pd.concat(s); s.index = s.index.round("min"); s = s[~s.index.duplicated()]; fd = s.groupby((s.index - pd.Timedelta(hours=4, minutes=1)).floor("D")).sum().reindex(days)
    F2[c] = fd.combine_first(f4[c]) if c in f4 else fd
O2 = pd.DataFrame(O2); print("price days a year", O2.notna().iloc[::6].groupby(grid[::6].year).sum().sum(axis=1).to_dict(), "no price at all", [c for c in new if not O2[c].notna().any()])
np.savez_compressed(D / "data/wide.npz", coins=np.array(C + new), O=np.hstack([Z["O"], O2.to_numpy("float32")]), F=np.hstack([F, pd.DataFrame(F2).fillna(0).to_numpy()]).astype("float32"), last=np.r_[Z["last"], np.array(last, float)], last_t=np.r_[pd.to_datetime(Z["last_t"]).to_numpy("datetime64[s]"), pd.to_datetime(pd.Series(lt)).to_numpy("datetime64[s]")])
