import numpy as np,pandas as pd,cmp as C
from day import sr,stat,legs,book
from night import true_price
x=C.lab(); x=x[true_price(x)>=5]; x=C.score(x); n=x[x.nq].copy(); days=pd.Index(np.sort(n.d.unique()))
n['gonly']=n.groupby('d').gu2.rank(pct=True); n['ponly']=n.groupby('d').pu2.rank(pct=True)
for nm,rk in (('mix','m2'),('trees rank only','gonly'),('additive rank only','ponly')): s,l=legs(n,5,rk); z=book(s,l,5,10,days,.0005,.0084); print(stat(z[z.index>='2015'],'lab scores '+nm))
u=pd.read_csv(C.H.parent/'ndx_stocks_in_play/returns_opening_auction_pairs.csv',index_col=0,parse_dates=True).ret
for y in (2024,2025,2026): v=u[u.index.year==y]; print(y,'lab file sum %',round(v.sum()*100,1),'best 5 days',round(v.nlargest(5).sum()*100,1),'worst 5',round(v.nsmallest(5).sum()*100,1),'by quarter',(v.groupby(v.index.quarter).sum()*100).round(1).to_dict(),'t',round(v.mean()/v.std()*len(v)**.5,1))
s,l=legs(n,5,'m2'); s=s[(s.x0<-10)&(s.d>='2026')]; l=l[(l.x0>10)&(l.d>='2026')]; print('2026 short bps',round(-s.e.mean()*1e4),'long',round(l.e.mean()*1e4),'top names',(pd.concat([-s.set_index('sym').e,l.set_index('sym').e]).groupby(level=0).sum().sort_values(ascending=False).head(6)*10).round(1).to_dict())
o=pd.read_csv(C.D/'day2_own_mean_draw.csv',index_col=0,parse_dates=True).ret; print('corr own/lab by year',{y:round(np.corrcoef(u[u.index.year==y],o[o.index.year==y])[0,1],2) for y in range(2015,2027)}); d=(u-o)[lambda v:v.index.year==2026]; print('2026 gap lab minus own %',round(d.sum()*100,1),'its 5 largest days',round(d.nlargest(5).sum()*100,1),'sd of a year of the gap %',round((u-o).std()*252**.5*100,1))
print(stat((u+o)/2,'half lab, half own'))
