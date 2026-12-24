"""What is the publication day worth? Return from the first open after the notice to round 20's entry open, and after it, by score at publication (rank inside last month's list), against the average stock."""
from sim import *
d=load(); rows=[]
for m in range(14,d.M):
    e=d.entix[m]; b=d.buy[m]; ok=(b>0)&(b<=e)&np.isfinite(d.sue[m])&np.isfinite(d.rec[m])&(d.V[m-1]>=1e7)
    if ok.sum()<100 or e>=d.T-25: continue
    r=[]
    for k in FACTS: ref=np.sort(d.__dict__[k][m-1]); ref=ref[np.isfinite(ref)]; r.append(np.searchsorted(ref,d.__dict__[k][m])/len(ref))
    s=np.nanmean(r,0); sc=prank(np.where(ok,s,np.nan)); OF=lambda t:np.where(np.isfinite(d.O[t]),d.O[t],d.CF[t]); Oe=OF(e); lid=np.where(np.isfinite(d.V[m-1])&(d.V[m-1]>=1e7))[0]
    for i in np.where(ok)[0]:
        t=b[i]; o=d.O[t,i]
        if not o>0: continue
        ref=lambda a,z:np.nanmean(z[lid]/a[lid])-1
        hh=(d.stamp[m,i]+28800)%86400/3600; pre=o/d.CF[max(t-6,0),i]-1; jump=o/d.CF[t-1,i]-1
        rows.append((m,i,e-t,sc[i],jump-ref(d.CF[t-1],OF(t)),d.CF[t,i]/o-1-ref(OF(t),d.CF[t]),Oe[i]/o-1-ref(OF(t),Oe),OF(min(e+20,d.T-1))[i]/Oe[i]-1-ref(Oe,OF(min(e+20,d.T-1))),d.up[t,i],pre,hh))
x=pd.DataFrame(rows,columns=['m','i','lead','sc','gap','day1','toentry','after','up','pre','hh']); x.to_parquet(H/'data/ev.parquet'); x['dec']=np.ceil(x.sc*10).clip(1,10)
print('events',len(x),'months',x.m.nunique()); print((x.groupby('dec')[['gap','day1','toentry','after','up']].mean()*100).round(2).to_string())
t=x[x.sc>.95]; g=t.groupby('m')[['gap','day1','toentry','after']].mean(); print('top 5%: mean %',(g.mean()*100).round(2).to_dict(),'t',(g.mean()/g.std()*len(g)**.5).round(1).to_dict()); print('top 10% by sessions before the usual entry'); print((x[x.sc>.9].groupby(x.lead.clip(0,8))[['gap','day1','toentry','after']].mean()*100).round(2).assign(n=x[x.sc>.9].groupby(x.lead.clip(0,8)).size()).to_string())

z=x[x.sc>.9]; z=z.assign(when=pd.cut(z.hh,[-1,8.5,13,13.5,14.4,17,24],labels=['before 8:30','8:30-13:00','13:00-13:30','13:30-14:25','14:25-17:00','later'])); print('top 10% by hour of notice: overnight jump after it, first day, to usual entry (excess %)'); print((z.groupby('when',observed=True)[['gap','day1','toentry','after']].mean()*100).round(2).assign(n=z.groupby('when',observed=True).size()).to_string())
