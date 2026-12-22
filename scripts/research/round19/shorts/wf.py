"""Walk-forward for the listing short on the hindsight-free event set (Binance firsts, Bybit firsts, Bybit's early life of coins later on Binance)."""
import itertools
from sigs import *; from hedges import series
H=series(); D=Data(); D2=Data("h1_byb.npy","h1_byb_meta.csv"); D.coins.update(D2.coins)
f=pd.read_csv(HERE/"out/first_dates.csv",index_col=0); lead={k:(pd.Timestamp(r.own0)-pd.Timestamp(r.born)).days for k,r in f.iterrows()}
t=table(D); first=t.groupby("key").day.min(); t=t[~t.key.isin(first[first<=18263+3].index)]; t["lead"]=t.key.map(lead).fillna(0)
EX={"v0":{}, "v0c4":dict(stop_tf=4),"h60t":dict(tgt=0,part=0,be_r=0,tstop=60),"h30t":dict(tgt=0,part=0,be_r=0,tstop=30),"t3h60":dict(tgt=3,part=0,be_r=0,tstop=60)}
WI=((3,25),(3,45),(8,25),(8,45)); FI={"any":(9,9),"down":(0,9),"weak":(0,.5)}; DI={"hh5":None,"2v":2.,"3v":3.}
def trades(w,fi,di,ex,fr,k=1.,**kw):
    r,c=FI[fi]; m=(t.age>=w[0])&(t.age<=w[1])&(t.r1<r)&(t.clv<c)
    if fr: m&=t.lead<=1
    d=t.hh5.clip(upper=.6) if DI[di] is None else (DI[di]*t.vol).clip(.05,.6)
    return run(D,*frames(t,m,d),k=k,**{**EX[ex],**kw})
if __name__=="__main__":
    res={};rows=[]
    for g in itertools.product(WI,FI,DI,EX,(0,1)):
        T,M=trades(*g); x=book(T,M,.01,.1,1.,H.mix,1.5,end="2026-11-30"); res[g]=x.astype(np.float32); rows.append(dict(zip("w f d x first".split(),g))|summ(T,x,"2021-01-01"))
    pd.to_pickle(res,HERE/"out/wf.pkl"); pd.DataFrame(rows).to_csv(HERE/"out/wf_grid.csv",index=False); print("done",len(rows))
