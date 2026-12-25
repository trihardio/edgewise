"""What my rebuilt desk adds to round 22's six books, with round 22's own judge (mix22.py). Old = my Filing Drift alone in the same simulator."""
import sys; from pathlib import Path
H=Path(__file__).resolve().parent; sys.dont_write_bytecode=True; sys.path.insert(0,str(H.parents[1]/"round22/portfolio")); import mix22 as M; import numpy as np,pandas as pd
z=np.load(H/"data/r7.npz"); d=pd.DatetimeIndex(np.load(H.parents[1]/"round19/us_factory/data/meta.npz")["days"].astype("datetime64[ns]")); R,R2=(pd.read_parquet(M.P/f"data/{k}.parquet") for k in ("R","R2"))
def day(x): s=pd.Series(x,d)["2016-01-01":"2026-12-21"]; i=(R.index>=s.index[0])&(R.index<=s.index[-1]); return s.reindex(R.index).fillna(0).where(i)   # empty, not zero, outside the test
J=[("mine","mine","mine2","fd"),("eng","eng","eng2","both"),("grow","grow","grow","fd"),("enggrow","eng_grow","eng_grow","both"),("fdonly","fd","fd","fd")]
for n,a,b,_ in J: M.ALL[n]=(None,"us",0,.5,None,0,None,"USD","now"); M.NAMES.append(n); M.PL[n]="us"; M.G[n]=0.; M.WHEN[n]="now"; R[n]=day(z[a]); R2[n]=day(z[b])
use=list(dict.fromkeys(M.N6+[j[0] for j in J])); T=M.plan(R,use); T["x2"]=(np.log1p(R.loc[:M.END,T.index]).mean()-np.log1p(R2.loc[:M.END,T.index]).mean())*365; D=M.dense(R,use); print((T[["mean","vol","plan","psr","x2"]]*[100,100,100,1,100]).round(1).to_string())
for f in (1.,2.):
    b=M.row(R,R2,D,T,"six of round 22",M.N6,fc=f); print("crypto",f,"six: planned",b["plan"],"bad",b["bad"])
    for n,_,_,how in J: m=[n if k==M.FN else k for k in M.N6 if not(how=="both" and k=="engineA")]; r=M.row(R,R2,D,T,n,m,fc=f); print("  ",n,"for","both" if how=="both" else "Filing Drift",": planned",r["plan"],"bad",r["bad"],"added",M.added(r,b),"tested at equal swings",M.gain(r["x"],b["x"]),flush=True)
