from sigs import *; from hedges import series
D=Data("h1_dec.npy","h1_dec_meta.csv"); t=table(D); H=series()
b=np.load(HERE/"data/btc_dec.npy"); day=(b[:,0]//24).astype(int); o=pd.Series(b[:,1],day).groupby(level=0).first(); c=pd.Series(b[:,4],day).groupby(level=0).last(); fr=pd.Series(b[:,6],day).groupby(level=0).sum()
hb=(c/o-1-fr); hb.index=pd.to_datetime(hb.index,unit="D",utc=True); hh=pd.concat([H.btc[:"2026-11-30"],hb["2026-12-01":]])
print("BTC Dec %.1f%%"%(((1+hb["2026-12-01":]).prod()-1)*100))
for nm,kw,w,cl in (("v0 weak 3-45",{},(3,45),.5),("v0 down 3-45",{},(3,45),9),("h60t weak",dict(tgt=0,part=0,be_r=0,tstop=60),(3,45),.5)):
    T,M=rule(D,t,w=w,clv=cl,**kw); x=book(T,M,.01,.1,1.,start="2026-08-05",end="2026-12-21"); y=book(T,M,.01,.1,1.,hh,1.,start="2026-08-05",end="2026-12-21")
    e=T[T.t>="2026-12-01"]; r=lambda x:round(((1+x["2026-12-01":]).prod()-1)*100,2)
    print(nm,"| Dec entries",len(e),"R %.2f"%e.R.mean() if len(e) else "","| Dec return short only",r(x),"BTC hedged",r(y),"| Aug-Nov entries",len(T)-len(e),round(T[T.t<"2026-12-01"].R.mean(),2))
    if nm=="v0 weak 3-45": print(e[["key","t","dist","R","why"]].round(2).to_string(index=False))
