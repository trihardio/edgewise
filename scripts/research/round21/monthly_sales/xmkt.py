"""Does the sales surprise of a Taiwanese industry move Korean and Japanese companies that trade like it? For the 400 most traded names of each country: the correlation of weekly
returns with each Taiwanese industry basket over the past two years weighs that industry's surprise (mean sue rank less the market's mean). Return from the open two sessions after the 11th to the next month's."""
import json,sys; from sim import *
P=H.parents[1]/'round20/asia_stocks/data/panel'; d=load(); I={x['公司代號']:x['產業別'] for f in('t5.json','t5o.json') for x in json.load(open(H/'data'/f))}
ind=np.array([I.get(c,'') for c in d.codes]); G=[g for g in sorted(set(ind)) if g and (ind==g).sum()>=12]; R=np.zeros_like(d.CF); R[1:]=d.CF[1:]/d.CF[:-1]-1; R=np.clip(np.nan_to_num(R),-.1,.1); B=np.stack([R[:,ind==g].mean(1) for g in G],1); wk=pd.to_datetime(d.days)
sur=np.full((d.M,len(G)),np.nan)
for m in range(d.M):
    r=prank(np.where(d.V[m]>=1e7,d.sue[m],np.nan))
    if np.isfinite(r).sum()>100: sur[m]=[np.nanmean(r[ind==g]) for g in G]; sur[m]-=np.nanmean(sur[m])
tw=pd.DataFrame(np.log1p(B),wk).resample('W-FRI').sum()
for c in('kr','jp'):
    dt=pd.DatetimeIndex(np.load(P/c/'dates.npy')); r=np.load(P/c/'R.npy',mmap_mode='r'); O=np.load(P/c/'O.npy',mmap_mode='r'); C=np.load(P/c/'C.npy',mmap_mode='r'); A=np.load(P/c/'A.npy',mmap_mode='r'); s0=dt.searchsorted(pd.Timestamp('2012-01-01')); ic=[];top=[];bot=[];ys=[];sh=[]
    if c=='kr' and r.shape[0]!=len(dt): r=r.T; O=O.T; C=C.T; A=A.T
    for m in range(26,d.M-1):
        if np.isnat(d.sig[m]) or np.isnat(d.sig[m+1]) or not np.isfinite(sur[m]).any(): continue
        t=dt.searchsorted(pd.Timestamp(d.sig[m]),side='right'); e=dt.searchsorted(pd.Timestamp(d.sig[m+1]),side='right')
        if e>=len(dt) or t-500<s0: continue
        liq=np.nanmean(np.nan_to_num(np.asarray(A[t-21:t-1],np.float32)),0); j=np.argsort(-liq)[:400]; w=np.clip(np.nan_to_num(np.asarray(r[t-500:t-1][:,j],np.float64)),-.3,.3); W=pd.DataFrame(np.log1p(w),dt[t-500:t-1]).resample('W-FRI').sum(); z=tw.reindex(W.index).fillna(0).values; X=W.values; X=X-X.mean(1,keepdims=True); z=z-z.mean(1,keepdims=True)
        X=(X-X.mean(0))/(X.std(0)+1e-9); z=(z-z.mean(0))/(z.std(0)+1e-9); co=X.T@z/len(z); sg=co@np.nan_to_num(sur[m]); c0=np.asarray(C[t,j],float); o=np.asarray(O[t,j],float); f=np.clip(np.nan_to_num(np.asarray(r[t+1:e][:,j],np.float64)),-.5,1.); fwd=(c0/o)*np.prod(1+f,0)-1; ok=(o>0)&(c0>0)&np.isfinite(fwd)&np.isfinite(sg)
        if ok.sum()<100: continue
        a,b=pd.Series(sg[ok]).rank(pct=True).values,pd.Series(fwd[ok]).rank(pct=True).values; ic.append(np.corrcoef(a,b)[0,1]); q=fwd[ok]-fwd[ok].mean(); top.append(q[a>.9].mean()); bot.append(q[a<=.1].mean()); ys.append(str(d.months[m])[:4])
    T=lambda v:np.mean(v)/np.std(v)*len(v)**.5; print(c,'months',len(ic),'rank correlation %.3f t %.1f | top tenth %.2f%% t %.1f | bottom tenth %.2f%% t %.1f'%(np.mean(ic),T(ic),np.mean(top)*100,T(top),np.mean(bot)*100,T(bot)),'top by year',(pd.Series(top).groupby(ys).mean()*100).round(1).to_dict(),flush=True)
