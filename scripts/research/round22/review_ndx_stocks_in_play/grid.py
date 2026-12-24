"""Price of the date from the cent grid. A month of split-adjusted OHLC sits on a grid of 0.01 x factor; the widest grid that fits gives the factor. -> data/true.parquet (sym, m, k = factor)"""
import duckdb,numpy as np,pandas as pd,pyarrow.parquet as pq
from pathlib import Path
H=Path(__file__).resolve().parent; RS=H.parents[1]; D=H/'data'; Y=RS/'round19/us_factory/data/yh.parquet'
def step(v):
    v=np.unique(v[v>0].astype('float64'))
    if len(v)<25: return np.nan
    d=np.diff(v); eps=v.max()*1.2e-7; d=d[d>4*eps]
    if len(d)<10: return np.nan
    d=np.sort(d); tol0=max(2*eps,2e-6)
    for base in d[[0,len(d)//50,len(d)//20,len(d)//10,len(d)//5]]:   # small gaps: each a few grid steps
        for k in range(1,41):
            G=base/k
            if G<=8*tol0: break                                    # finer than Yahoo's own rounding: cannot tell
            for _ in range(2): n=np.round(v/G); ok=np.abs(v-n*G)<=G*.1; G=(v*n)[ok].sum()/(n*n)[ok].sum() if ok.sum()>5 else G
            if (np.abs(v-np.round(v/G)*G)<=tol0+G*.03).mean()>=.8: return G/.01
    return np.nan
if __name__=='__main__':
    x=pq.read_table(D/'p.parquet',columns=['sym'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas().sym.unique()
    c=duckdb.connect(); c.execute("set memory_limit='600MB'"); c.register('s',pd.DataFrame({'sym':x}))
    c.execute(f"create table a as select sym,date_trunc('month',d) m,d,o,h,l,c from '{Y}' semi join s using(sym) where d>='2012-12-01' and o>0"); out=[]
    for i in range(0,len(x),300):
        c.register('q',pd.DataFrame({'sym':x[i:i+300]})); a=c.sql("select * from a semi join q using(sym) order by sym,m").df(); V=a[['o','h','l','c']].values; g=a.groupby(['sym','m'],sort=False).indices
        out+= [(s,m,step(V[ix].ravel())) for (s,m),ix in g.items()]
    t=pd.DataFrame(out,columns=['sym','m','k']); t['m']=t.m.astype('datetime64[us]'); t.to_parquet(D/'true.parquet',index=False); print('months',len(t),'solved',t.k.notna().mean().round(3))
    r=pq.read_table(D/'p.parquet',columns=['sym','d','pc','raw'],filters=[('adv','>=',5e7),('d','>=',pd.Timestamp('2013-01-01'))]).to_pandas(); r['f']=r.pc/r.raw; r['m']=r.d.dt.to_period('M').dt.to_timestamp().astype('datetime64[us]')
    r=r.groupby(['sym','m']).f.agg(['min','max']).reset_index(); r=r[(r['max']/r['min']-1)<1e-4].merge(t,on=['sym','m']); r['q']=r.k/r['min']; k=r.k.notna()
    print('LSE factor 1:',((r['min']-1).abs()<1e-4).mean().round(3),'| grid agrees where LSE says 1',((r.q-1).abs()<.02)[k&((r['min']-1).abs()<1e-4)].mean().round(4),'| where LSE has a split',((r.q-1).abs()<.02)[k&((r['min']-1).abs()>1e-4)].mean().round(4))
    b=r[k&((r.q-1).abs()>.02)]; b=b.assign(z=b.q.round(2)); print(b.z.value_counts().head(14).to_dict()); w=b.groupby('sym').agg(n=('m','size'),q=('q','median'),lse=('min','median')).sort_values('n',ascending=False); print(len(w),'names'); print(w.head(25).round(3).T.to_string()[:2200])
