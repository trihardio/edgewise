"""Float as a factor: unlocked supply / final supply in the schedule file, among coins 30+ days old. Net of funding, against the alt basket."""
from infl2 import *
mx=S.loc[:"2027-12-31"].iloc[-1]; fl=(S/S.max()).reindex(index=L.o.index,columns=L.o.columns); U=fl.notna()&L.live&(L.qv>2e6)&(L.age>30)
for lo,hi in ((0,.1),(.1,.2),(.2,.35),(.35,.5),(.5,.75),(.75,1.01)):
    m=U&(fl>lo)&(fl<=hi); d=(L.net.where(m).mean(axis=1)-alt)[m.sum(axis=1)>=2]["2021":]; print(lo,hi,"n %.0f bp/day %+.1f t %+.1f"%(m.sum(axis=1)["2021":].mean(),d.mean()*1e4,d.mean()/d.std()*len(d)**.5),(d.groupby(d.index.year).mean()*1e4).round(0).tolist())
f=fac(30)
for nm,mm in {"jump>.2 float<25%":(fl<.25),"jump>.2 float>25%":(fl>=.25)}.items(): x,W,_=bk(f,.2,mask=mm); p(nm,x,W)
for nm,mm in {"weak: below ma20":L.F["ma20"]<0,"strong: above ma20":L.F["ma20"]>=0,"funding<-0.05%/d":L.F["fund3"]<-.0005,"funding>0":L.F["fund3"]>0}.items(): x,W,_=bk(f,.2,mask=mm); p(nm,x,W)
# days to the jump
E2=E.copy(); E2["day"]=pd.to_datetime(E2.day,utc=True); big=E2[(E2.cliff>=.15)]
ex=(-(L.net.where(L.live&(L.qv>2e6)&(L.age>30)))).add(alt,axis=0); idx=L.o.index
R_=[]
for k,d in zip(big.key,big.day):
    i=idx.get_indexer([d])[0]
    if i>70 and i+45<len(idx): R_.append(ex[k].iloc[i-60:i+45].to_numpy())
R_=np.array(R_); c=np.nanmean(R_,axis=0); print("events",len(R_),"cum % by window -60..-45,-30,-20,-10,-5,0,5,10,20,45:",[round(np.nansum(c[a:b])*100,1) for a,b in ((0,15),(15,30),(30,40),(40,50),(50,55),(55,60),(60,65),(65,70),(70,80),(80,105))])
