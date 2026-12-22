"""The reviewer's loader, to 2026-12-21. Run order: mkdir data, load.py, dec.py (December from Binance), picks_v.py, picks_c.py, late3.py, fixture.py, sigall.py."""
import pathlib, numpy as np, pandas as pd
R=pathlib.Path('.'); P=R/"scripts/research/round16/p2_data"; D=pathlib.Path(__file__).parent/"data"
T=pd.date_range("2020-01-01","2026-12-21 23:00",freq="h",tz="UTC")
def syms(): return sorted(f.stem for f in (P/"binance/1h").glob("*.parquet"))
def mm(k): return np.load(D/f"{k}.npy",mmap_mode="r")
if __name__=="__main__":
    S=syms(); out={k:np.lib.format.open_memmap(D/f"{k}.npy","w+",np.float32,(len(T),len(S))) for k in ("open","high","low","close","qv","fund")}
    nof=[]
    for j,s in enumerate(S):
        d=pd.read_parquet(P/f"binance/1h/{s}.parquet",columns=["open","high","low","close","quote_volume"])
        tr=d.index[d.quote_volume>0]; d=d.loc[tr[0]:tr[-1]].reindex(T)
        for k,c in zip(("open","high","low","close","qv"),d.columns): out[k][:,j]=d[c].to_numpy(np.float32)
        f=P/f"binance/funding/{s}.parquet"
        if f.exists():
            r=pd.read_parquet(f).rate; r.index=r.index.floor("h"); out["fund"][:,j]=r.groupby(level=0).sum().reindex(T).fillna(0).to_numpy(np.float32)
        else: nof.append(s); out["fund"][:,j]=0
    pd.Series(S).to_csv(D/"syms.csv",index=False,header=["s"]); print(len(S),"no funding",nof)
