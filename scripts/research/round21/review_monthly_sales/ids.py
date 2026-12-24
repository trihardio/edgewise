import pandas as pd,glob,json,numpy as np
al=[];
for g in sorted(glob.glob('../monthly_sales/data/cn/*.parquet')): al.append(pd.read_parquet(g,columns=['id','t','rev','title']).assign(pub=g[-15:-8]))
d=pd.concat(al); print('all notices',len(d)); r=d[d.rev].sort_values(['pub','id']).copy()
# robust: compare with the median moment of the 41 neighbouring ids of all notices
d=d.sort_values('id'); d['med']=d.t.rolling(41,center=True,min_periods=5).median(); d['gap']=(d.t-d.med)/3600; r=d[d.rev]
print('sales notices stamped >3h / >12h / >24h before their id neighbours',[(int((r.gap<-h).sum())) for h in(3,12,24)],'after',[(int((r.gap>h).sum())) for h in(3,12,24)])
b=r[r.gap<-12]; print(b.groupby(b['pub'].str[:4]).size().to_dict()); print(b['pub'].value_counts().head(12).to_dict()); t=pd.to_datetime(b.t+28800,unit='s'); m=pd.to_datetime(b.med+28800,unit='s'); print(pd.DataFrame(dict(id=b.id,t=t,near=m,ti=b.title.str[:28])).iloc[::max(1,len(b)//12)].to_string())
b.to_pickle('data/backdated.pkl')
l=pd.read_csv('../monthly_sales/data/bench.csv') if glob.glob('../monthly_sales/data/bench.csv') else None
z=np.load('../monthly_sales/data/bench.npz',allow_pickle=True); print(z.files,[z[k].shape for k in z.files])
j=json.load(open('../../round20/review_asia_stocks/data/y_0050.TW.json'))['chart']['result'][0]; ix=pd.to_datetime(np.array(j['timestamp'])+8*3600,unit='s').normalize(); b=pd.Series(j['indicators']['adjclose'][0]['adjclose'],index=ix).dropna().astype(float); r=b.pct_change(); print('0050 by year',{int(y):round(((1+x).prod()-1)*100) for y,x in r[r.index.year>=2015].groupby(r[r.index.year>=2015].index.year)})
s=pd.read_csv('../monthly_sales/returns_tw_sales_publication.csv',parse_dates=['date']).set_index('date').ret
for w in(1,5,21): q=pd.concat([s,r],axis=1).dropna().rolling(w).sum().iloc[::w].dropna(); print('beta on',w,'day sums',round(q.cov().iloc[0,1]/q.iloc[:,1].var(),2))
