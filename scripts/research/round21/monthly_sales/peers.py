"""Read-through: companies that have not published yet, scored by the sales of the peers that have (peers = 15 stocks whose market-free returns moved most alike over the past 250 days). Return from the open to round 20's entry day, which contains their own notice."""
from sim import *
d=load(); R=np.zeros_like(d.CF); R[1:]=d.CF[1:]/d.CF[:-1]-1; R=np.nan_to_num(R.astype(np.float32)); R=np.clip(R,-.1,.1); rows=[]
for m in range(14,d.M):
    e=d.entix[m]; b=np.where(d.buy[m]>0,np.minimum(d.buy[m],e),e); lid=np.where((d.V[m-1]>=1e7)&np.isfinite(d.sue[m-1]))[0]
    if (d.buy[m]>0).sum()<300 or e>=d.T or e<300: continue
    q=R[e-262:e-12,:][:,lid]; q=q-q.mean(1,keepdims=True); q=q/(q.std(0)+1e-9); c=q.T@q/len(q); np.fill_diagonal(c,-1)
    r=[]
    for k in FACTS: ref=np.sort(d.__dict__[k][m-1]); ref=ref[np.isfinite(ref)]; v=d.__dict__[k][m][lid]; r.append(np.where(np.isfinite(v),np.searchsorted(ref,v)/len(ref),np.nan))
    s=np.nanmean(r,0); near=np.argsort(-c,1)[:,:15]; old=np.nanmean([prank(d.__dict__[k][m-1][lid]) for k in FACTS],0); mom=prank(d.mom[e-12][lid])
    for back in (4,3,2,1):
        t=e-back; pub=(b[lid]<=t)&np.isfinite(s)
        if pub.sum()<50: continue
        so=s-np.nanmean(s[pub]); w=pub[near]*np.clip(np.take_along_axis(c,near,1),0,None); sig=(w*np.nan_to_num(so[near])).sum(1)/w.sum(1); ok=(~pub)&(pub[near].sum(1)>=3)&(d.O[t][lid]>0)&~d.up[t][lid]
        z=d.O[e][lid]; z=np.where(np.isfinite(z),z,d.CF[e][lid]); ret=z/d.O[t][lid]-1; ret=ret-np.nanmean(ret)
        for j in np.where(ok&np.isfinite(ret)&np.isfinite(sig))[0]: rows.append((m,back,lid[j],sig[j],old[j],mom[j],s[j],ret[j]))
x=pd.DataFrame(rows,columns=['m','back','i','sig','old','mom','own','ret']); x.to_parquet(H/'data/peers.parquet'); g=x.groupby(['m','back']); x['q']=np.ceil(g.sig.rank(pct=True)*5); x['qo']=np.ceil(g.old.rank(pct=True)*5)
print('rows',len(x),'months',x.m.nunique()); print('return to entry day by read-through fifth (rows) and sessions left (cols), %'); print((x.pivot_table(index='q',columns='back',values='ret')*100).round(2).to_string()); print('own later score by fifth',x.groupby('q').own.mean().round(3).to_dict())
print('by last month\'s own score'); print((x.pivot_table(index='qo',columns='back',values='ret')*100).round(2).to_string())
for nm,k in(('read-through',x.q==5),('last month',x.qo==5),('both',(x.q==5)&(x.qo==5))):
    y=x[k].groupby(['back','m']).ret.mean().groupby('back').agg(['mean','std','size']); print(nm,{b:(round(r['mean']*100,2),round(r['mean']/r['std']*r['size']**.5,1)) for b,r in y.iterrows()})
