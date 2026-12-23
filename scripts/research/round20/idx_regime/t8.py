"""Every asset and every round 19 IDX book by fifth of the local score and by its direction; no costs; the state is two closes old."""
from dial import *
F,Y,cash,idx=load(); R=rank(feats(F,Y)); L=["br50","br200","nhnl","x200","y60","spr200","idr60","rv"]; sc=R[L].mean(axis=1); q=rank(sc); B=books(idx); un=pd.read_parquet(D/"gate1_10_ret.parquet")["none"].astype(float).reindex(idx)
A={"IHSG":F.X.pct_change(),"LQ45":Y["_JKLQ45"].pct_change(fill_method=None),"EIDO $":Y.EIDO.pct_change(fill_method=None),"top45":F.bk,"next100":F.bs,"EW all liquid":F.ewl,"USD/IDR":Y.IDR.pct_change(fill_method=None),"gold in Rp":(Y.GLD*Y.IDR).pct_change(fill_method=None),"SPY in Rp":(Y.SPY*Y.IDR).pct_change(fill_method=None),"ungated leaders":un}|{k:B[k] for k in B}
sh=lambda x:x.mean()/x.std()*243**.5; c=np.ceil(q.shift(2)*5); up=(sc>sc.shift(20)).shift(2)
print("% a year / Sharpe; fifth 1 = worst score; then low half rising, low half falling, high half rising, high half falling")
for k,r in A.items():
    r=r["2008":].dropna(); d=c.reindex(r.index); u=up.reindex(r.index); lo=d<=2; hi=d>=4
    print(f"{k:16s}"," ".join(f"{r[d==i].mean()*24300:5.0f}/{sh(r[d==i]):4.1f}" for i in range(1,6)),"|"," ".join(f"{r[m].mean()*24300:5.0f}/{sh(r[m]):4.1f}" for m in (lo&u,lo&~u,hi&u,hi&~u)))
d=c["2008":]; print("days per fifth",d.value_counts().sort_index().to_dict(),"spells",{i:int(((d==i)&(d.shift()!=i)).sum()) for i in range(1,6)},"spells of low half (<=2)",int(((d<=2)&(d.shift()>2)).sum())); print("now",round(float(sc.iloc[-1]),2),"rank",round(float(q.iloc[-1]),2),R[L].iloc[-1].round(2).to_dict())
