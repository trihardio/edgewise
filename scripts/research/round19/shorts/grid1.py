"""Listing short, grid 1: entry window x filter x stop distance x exit, unhedged / BTC / alt hedge. 1% risk, 10% coin cap, 2x gross cap."""
import itertools
from trade import *
L=Lab(); D=Data(); c,h=L.P["close"],L.P["high"]
hh5=h.rolling(5,min_periods=4).max(); v0=(np.maximum(hh5-c,.05*c)/c).shift(1)
V=L.F["vol"]
DI={"hh5":v0.clip(upper=.6),"2v":(2*V).clip(.05,.6),"3.5v":(3.5*V).clip(.05,.6),"5v":(5*V).clip(.08,.8)}
EX={"v0":{}, "v0c4":dict(stop_tf=4),"v0c24":dict(stop_tf=24),
    "h30":dict(tgt=0,part=0,be_r=0,tstop=30,stop_tf=24),"h60":dict(tgt=0,part=0,be_r=0,tstop=60,stop_tf=24),"h60t":dict(tgt=0,part=0,be_r=0,tstop=60,stop_tf=1),
    "h90":dict(tgt=0,part=0,be_r=0,tstop=90,stop_tf=24),"tr60":dict(tgt=0,part=0,be_r=0,tstop=90,stop_tf=24,trail=1.),"t3h60":dict(tgt=3,part=0,be_r=0,tstop=60,stop_tf=24)}
FI={"any":L.live,"down":L.F["r1"]<0,"weak":(L.F["r1"]<0)&(L.F["clv"]<.5)}
WI={"3-25":(3,25),"8-25":(8,25),"3-45":(3,45),"8-60":(8,60)}
E=(L.age>180)&(L.qv.rank(axis=1,ascending=False)<=60); alt=L.net.where(E).mean(axis=1).fillna(0); btc=L.btc-L.btcf
if __name__=="__main__":
    res={};rows=[]
    for w,fi,di,ex in itertools.product(WI,FI,DI,EX):
        sig=(L.age_own>=WI[w][0])&(L.age_own<=WI[w][1])&FI[fi]&L.live&(L.qv>3e5)
        T,M=run(D,sig,DI[di],**EX[ex])
        for hn,hd,hk in (("no",None,1),("btc",btc,1),("alt",alt,2)):
            x=book(T,M,.01,.1,2.,hd,hk,end="2026-11-30"); res[(w,fi,di,ex,hn)]=x.astype(np.float32)
            rows.append(dict(w=w,f=fi,d=di,x=ex,h=hn,**summ(T,x,"2021-01-01")))
    pd.to_pickle(res,HERE/"out/grid1.pkl"); t=pd.DataFrame(rows); t.to_csv(HERE/"out/grid1.csv",index=False); print("done",len(t))
