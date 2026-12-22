from trade import *
L=Lab(); D=Data()
c,h=L.P["close"],L.P["high"]
hh5=h.rolling(5,min_periods=5).max()
dist=np.maximum(hh5-c,.05*c)/c; dist=dist.shift(1); down=(c<c.shift(1)).shift(1,fill_value=False)
hedg=(L.btc-L.btcf)
for nm,ag in {"spot":L.age_spot,"born":L.age,"own":L.age_own}.items():
  for a,b in ((11,25),(5,90),(25,90),(90,180)):
    sig=(ag>=a)&(ag<=b)&down&L.live
    T,M=run(D,sig,dist)
    chk=np.bincount(M[:,0].astype(int),M[:,2],len(T))
    assert np.allclose(chk,T.pnl),(abs(chk-T.pnl).max())
    x=book(T,M,.01,.2,3.); y=book(T,M,.01,.2,3.,hedg)
    print(nm,a,b,summ(T,x,"2021-01-01"),"| hedged",{k:round(v,2) for k,v in stat(y,"2021-01-01").items()},"R24H2+",round(T.R[T.t>="2024-07"].mean(),3))
