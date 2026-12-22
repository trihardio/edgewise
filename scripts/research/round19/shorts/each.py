"""Outcome of a short opened on EVERY day of a perp's first 180 days (overlapping), for a few exit plans. Table for the entry study."""
from trade import *
L=Lab(); D=Data(); c,h=L.P["close"],L.P["high"]
hh5=h.rolling(5,min_periods=5).max(); dist=(np.maximum(hh5-c,.05*c)/c).shift(1)
PL={"v0":{}, "wide":dict(tgt=0,part=0,be_r=0,tstop=30,stop_tf=24,hard=3.), "plain60":dict(tgt=0,part=0,be_r=0,tstop=60,stop_tf=24,hard=3.),"c4":dict(stop_tf=4)}
btc=(L.btc-L.btcf); cb=btc.cumsum(); cb.index=cb.index.tz_localize(None); cb=cb.shift(1).fillna(0)
sig=(L.age_own>=3)&(L.age_own<=180)&L.live&(L.qv>3e5)
rows=None
for nm,kw in PL.items():
    p={**DEF,**kw}; days=sig.index.values.astype("datetime64[D]").astype(int); out=[]
    for key in sig.columns[sig.any()]:
        if key not in D.coins: continue
        a,at,cls=D.coins[key]; a=np.array(a); s=sig[key].to_numpy(); ds=dist[key].to_numpy()
        ps=PS(p["tgt"],p["part_r"],p["part"],p["be_r"],p["trail"],p["hard"],p["tstop"],p["stop_tf"],5e-4 if key.startswith("binance") else 5.5e-4,lib.SLIP[cls],0)
        o=np.empty((1,5)); mk=np.empty((400,4)); nk=ctypes.c_int(); f=lambda x:x.ctypes.data_as(ctypes.c_void_p); fa=f(a)
        for d,x in zip(days[s],ds[s]):
            if d in at and np.isfinite(x):
                e=np.array([at[d]],np.int32); dd=np.array([x]); SO.run(fa,len(a),f(e),f(dd),1,ctypes.byref(ps),f(o),f(mk),ctypes.byref(nk),0)
                out.append((key,d,x,o[0,2],o[0,3],int(a[int(o[0,1]),0]//24)))
    t=pd.DataFrame(out,columns=["key","d","dist",f"R_{nm}",f"pnl_{nm}",f"d1_{nm}"]); t["t"]=pd.to_datetime(t.d,unit="D")
    e=pd.to_datetime(t[f"d1_{nm}"],unit="D")+pd.Timedelta(days=1)
    bt=cb.reindex(e).ffill().to_numpy()-cb.reindex(t.t).to_numpy(); t[f"RH_{nm}"]=t[f"R_{nm}"]+bt/t.dist
    rows=t if rows is None else rows.merge(t.drop(columns=["t","dist"]),on=["key","d"])
    print(nm,len(t),round(t[f"R_{nm}"].mean(),3),round(t[f"RH_{nm}"].mean(),3))
for k,X in {**L.F,"age_own":L.age_own,"age_spot":L.age_spot}.items():
    s=X.replace([np.inf,-np.inf],np.nan); s.index=s.index.tz_localize(None); s=s.stack(future_stack=True).rename("f_"+k); s.index.names=["t","key"]
    rows=rows.merge(s.reset_index(),on=["t","key"],how="left")
rows.to_parquet(HERE/"data/each.parquet"); print(rows.shape)
