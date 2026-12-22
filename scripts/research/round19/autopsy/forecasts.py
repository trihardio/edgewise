import pandas as pd, numpy as np
f=pd.read_csv('data/crypto-forecasts.csv').dropna(subset=['y','p_up'])
f['s']=np.sign(f.p_up-.5); f['g']=f.s*f.y*1e4
for k,x in f.groupby(['side','h']):
    x=x.sort_values('as_of'); nz=x.iloc[::k[1]]; st=(x.p_up-.5).abs(); hi=x[st>=st.quantile(.8)]
    print(k,'n',len(x),'indep',len(nz),'acc',round((x.g>0).mean(),3),'gross bps',round(x.g.mean(),1),'t(nonovl)',round(nz.g.mean()/nz.g.std()*len(nz)**.5,2),'| top20% conf bps',round(hi.g.mean(),1),'acc',round((hi.g>0).mean(),2),'| IC',round(x.p_up.corr(x.y,method='spearman'),3),'up%',round((x.y>0).mean(),2),'pred up%',round((x.s>0).mean(),2))
d=pd.read_csv('data/crypto-daily-forecasts.csv').dropna(subset=['y']); c=d[d.what=='close']
print(c.groupby('side').apply(lambda x: pd.Series(dict(n=len(x),acc=((x.p_up>.5)==(x.y>0)).mean())),include_groups=False))
