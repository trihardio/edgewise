import pandas as pd, numpy as np
import os; H=os.path.dirname(os.path.abspath(__file__))
m=pd.read_pickle(H+"/data/m.pkl"); q=pd.read_pickle(H+"/data/q.pkl"); m['v']=m.v.astype(float)
m['have']=m.t.isin(set(q.t)); m['dx']=(m.f-m.x)*100
m['vb']=pd.cut(m.v,[-1,0,100,300,1000,5000,1e9]); print(m.groupby(['s','vb','have'],observed=True).size().unstack())
m['db']=pd.cut(m.dx.abs(),[-1,.25,.5,1,2,3,5,100]); print(m[m.v>300].groupby(['s','db','have'],observed=True).size().unstack())
d=m[(m.v>300)&(m.s=='KXAAAGASD')].groupby('day').have.mean(); print("days with no/partial/all candle files", (d==0).sum(), ((d>0)&(d<1)).sum(), (d==1).sum()); print("no-candle days", [str(x)[5:10] for x in d[d<1].index][:90])
