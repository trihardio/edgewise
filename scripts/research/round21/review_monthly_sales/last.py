"""Writes the corrected daily returns and compares them with round 20's two reviewed books."""
import pandas as pd,numpy as np
s=pd.read_pickle('data/fixlab_all.pkl'); s.index.name='date'; s.rename('ret').reset_index().to_csv('returns_tw_sales_publication_corrected.csv',index=False)
m=pd.read_pickle('data/chain_base.pkl'); m.index.name='date'; m.rename('ret').reset_index().to_csv('returns_tw_sales_publication_own_rebuild.csv',index=False)
rd=lambda f:pd.read_csv('../../round20/review_asia_stocks/'+f,index_col=0,parse_dates=True).iloc[:,0]
a,b=rd('returns_tw_sales_main_corrected.csv'),rd('returns_tw_sales_tpex_corrected.csv')
for n,x in(('repaired',s),('mine',m)):
    z=pd.concat([x,a,b],axis=1,keys=['n','a','b']).dropna(); o=(z.a+z.b)/2; e=z.n*o.std()/z.n.std()-o; g=e.groupby(e.index.year).sum()*100
    print(n,'corr main %.2f tpex %.2f'%(z.n.corr(z.a),z.n.corr(z.b)),'gain at equal swings %.1f points a year, t %.1f'%(e.mean()*24400,e.mean()/e.std()*len(e)**.5),{int(k):round(v) for k,v in g.items()},'without best year %.1f'%g.drop(g.idxmax()).mean())
l=pd.read_csv('../monthly_sales/data/live.csv',dtype=str); print(l.head(3).to_string()); mine='2031 2530 2069 6743 4167 6221 2030 2607 5493 6613 6150 6108 7730 4162 5209 4961 3311 1558 6658 8415'.split(); c=[k for k in l.columns if l[k].astype(str).str.fullmatch(r'\d{4}').all()]; print(len(l),{k:len(set(l[k][:20])&set(mine)) for k in c})
