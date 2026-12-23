"""fills at the whole day's average price instead of the opening auction; and how big an order is against the day's trade"""
from core import *; import warnings; warnings.simplefilter('ignore')
for b,y0,c0,V0 in(('sii',2004,2007,('mix',10,4)),('otc',2012,2015,('mix',40,2))):
    A=panel(b); G=facts(A); U,S=scores(A,G); Rr=returns(A); p=pd.read_parquet(f'data/px_{b}.parquet'); p=p[p.date==p.groupby('fm').date.transform('max')]; p['vw']=p.val/p.vol.where(p.vol>0)
    vw=p.pivot(index='fm',columns='code',values='vw').reindex(index=A['fms'],columns=A['codes']).values; ok=(vw>=.8*A['O'])&(vw<=1.25*A['O']); B=dict(A); B['O']=np.where(ok,vw,A['O']); R2=returns(B); R2=(R2[0],R2[1],Rr[2],Rr[3],R2[4])
    for tag,R in(('open',Rr),('day average',R2)):
        c,_=chain({v:book(A,S[v[0]],R,v[1],v[2])[0] for v in VERS},A,y0,c0); s=stat(c); print(b,tag,f"{s['cagr']:.1f} {s['sh']:.2f} {s['dd']:.1f}",flush=True)
    H=book(A,S[V0[0]],Rr,V0[1],V0[2],detail=True)[2]; yr=pd.to_datetime(A['ent']).year.values; x=np.array([(A['Ve'][t,i],yr[t],A['O'][t,i],gg) for t,ii,w,g in H for i,gg in zip(ii,g) if yr[t]>=c0]); print('  held',V0,'day value TWD m 5/25/50 pct',(np.nanpercentile(x[:,0],[5,25,50])/1e6).round(1),'gains from best 1%% of position months %.0f%%'%(100*np.sort(x[:,3])[::-1][:len(x)//100].sum()/x[:,3].sum()),'up %.0f%%'%(100*(x[:,3]>0).mean()))
