"""My exchange-built monthly returns against Yahoo's adjusted opens, for every name the lab fetched"""
from core import *; import os
Y='../asia_stocks/data/tw/yahoo/'
for b in('sii','otc'):
    A=panel(b,divtax=0.); r,gone,cb,cs,px=returns(A); G=facts(A); U,S=scores(A,G); H=book(A,S['mix'],(r,gone,cb,cs,px),10,4,detail=True)[2]; held=np.zeros(r.shape,bool)
    for t,i,w,g in H: held[t,i]=True
    ent=pd.DatetimeIndex(A['ent']); y=np.full(r.shape,np.nan); have=0
    for j,c in enumerate(A['codes']):
        f=Y+c+'.parquet'
        if not os.path.exists(f): continue
        x=pd.read_parquet(f)
        if len(x)<10: continue
        have+=1; ao=(x.o*x.a/x.c).where((x.o>0)&(x.c>0)); ao=ao[~ao.index.duplicated()].reindex(ent).values; y[:-1,j]=ao[1:]/ao[:-1]-1
    ok=np.isfinite(y)&np.isfinite(r)&U; d=np.log1p(r)-np.log1p(y); yr=ent.year.values
    print(b,'names with yahoo',have,'held',held.sum(),'held with yahoo',(held&ok).sum())
    print(pd.DataFrame({'n':[ok[yr==q].sum() for q in range(2005,2027)],'off5':[(np.abs(d[yr==q])[ok[yr==q]]>.05).mean() for q in range(2005,2027)],'heldn':[(held&ok)[yr==q].sum() for q in range(2005,2027)],'held_off5':[(np.abs(d[yr==q])[(held&ok)[yr==q]]>.05).sum() for q in range(2005,2027)],'held_mine_minus_yahoo':[(r-y)[yr==q][(held&ok)[yr==q]].mean()*100 for q in range(2005,2027)]},index=range(2005,2027)).round(4).dropna().to_string())
    q=np.argwhere(held&ok&(np.abs(d)>.05)); q=sorted(q.tolist(),key=lambda z:-abs(d[z[0],z[1]]))[:14]
    for t,j in q: print(A['fms'][t],A['codes'][j],'mine %.2f yahoo %.2f open %.2f'%(r[t,j],y[t,j],A['O'][t,j]))
