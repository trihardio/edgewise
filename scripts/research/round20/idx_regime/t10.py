"""Strong breadth but a falling rupiah or rising yields: how often, when, and is it bad in every era?"""
from dial import *
F,Y,cash,idx=load(); R=rank(feats(F,Y)); B=books(idx); un=pd.read_parquet(D/"gate1_10_ret.parquet")["none"].astype(float).reindex(idx); mix=B[["leaders","neural","trend","rescue"]].mean(axis=1)
sh=lambda x:x.mean()/x.std()*243**.5; br=rank(F.br50.ewm(span=5).mean())
V={"idr60 worst third":R.idr60<1/3,"y60 worst third":R.y60<1/3,"either":(R.idr60<1/3)|(R.y60<1/3),"both":(R.idr60<1/3)&(R.y60<1/3),"mean<.4":R[["idr60","y60"]].mean(axis=1)<.4}
E=[("2008","2013"),("2014","2019"),("2020","2026")]
for hb,hn in ((br>2/3,"top third of breadth"),(F.br50>.5,"over half of stocks above 50d"),(br>.5,"upper half of breadth")):
    for vn,v in V.items():
        a=(hb&v).shift(2).fillna(False).astype(bool); g=(hb&~v).shift(2).fillna(False).astype(bool); sp=int((a&~a.shift(fill_value=False))["2008":].sum())
        print(f"{hn[:22]:22s} {vn:18s} days {int(a['2008':].sum())} spells {sp}",end=" ")
        for n,r in (("nx",F.bs),("lead",un),("mix",mix)):
            r=r.dropna(); print(n," ".join(f"{r[a.reindex(r.index)][s:e].mean()*24300:4.0f}v{r[g.reindex(r.index)][s:e].mean()*24300:3.0f}" for s,e in E),end=" | ")
        print()
a=((br>2/3)&V["either"]); s=a["2008":]; print("days by year",s.groupby(s.index.year).sum().to_dict())
