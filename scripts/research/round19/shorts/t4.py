from sigs import *; import t2
from t1 import both,L,btc,alt
D=Data(); D2=Data("h1_byb.npy","h1_byb_meta.csv"); D.coins.update(D2.coins); t=table(D)
f=pd.read_csv(HERE/"out/first_dates.csv",index_col=0); lead={k:(pd.Timestamp(r.own0)-pd.Timestamp(r.born)).days for k,r in f.iterrows()}
for w in ((3,25),(3,45),(8,25)):
  for clv in (.5,1.01):
    T,M=rule(D,t,w=w,clv=clv); T["ex"]=T.key.str.split(":").str[0]; T["lead"]=T.key.map(lead).fillna(0); T["y"]=T.t.dt.year; s=T[T.y>=2021]
    x=book(T,M,.01,.1,1.,both,1.5,end="2026-11-30"); t2.show(f"{w} clv<{clv} n{len(s)} R{s.R.mean():.3f}",x)
    if clv==.5:
        print("  venue",s.groupby("ex").R.agg(["size","mean"]).round(3).T.to_dict()); b=s[s.ex=="binance"]; print("  binance by days already on Bybit/spot",b.groupby(pd.cut(b.lead,[-1,1,7,30,120,5000])).R.agg(["size","mean"]).round(2).T.to_string())
        print("  bybit first, all coins:",round(s[s.ex!="binance"].R.mean(),3),s[s.ex!="binance"].groupby("y").R.mean().round(2).to_dict())
