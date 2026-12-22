"""Did each paper fill exist? entry/exit against the 1m bar; and baseline replay against the ledger."""
from replay import *
a=load(); a['r0']=run(a)
tr=a[a.src=='trades'].copy()
rows=[]
for p in tr.itertuples():
    B=bars(p.sym)
    if B is None: continue
    def bar(t):
        i=np.searchsorted(B[:,0],t//60*60); return B[i] if i<len(B) and B[i,0]==t//60*60 else None
    b=bar(p.opened); x=bar(p.closed)
    lag=np.nan
    rows.append((p.id,p.grp,p.type,p.reason, None if b is None else max(b[3]-p.entry,p.entry-b[2],0)/p.entry*1e4, None if x is None else max(x[3]-p.exit,p.exit-x[2],0)/p.exit*1e4, (p.opened-p.t0)/60))
d=pd.DataFrame(rows,columns='id grp type reason e_out x_out wait'.split())
print(d.groupby(['grp','type'])[['e_out','x_out']].describe(percentiles=[.5,.9]).round(1).T.to_string()[:2500])
print('entries >15bps outside bar',(d.e_out>15).sum(),'exits >15bps',(d.x_out>15).sum())
print('ledger filled & replay filled', tr.r0.notna().sum(), len(tr)); 
u=a[a.src=='unfilled']; print('unfilled in ledger, filled in replay', u.r0.notna().sum(), len(u))
m=tr[tr.r0.notna()&tr.r.notna()&tr.grp.eq('lim_intra')]; print('ledger R',m.r.mean().round(3),'replay hold',m.r0.mean().round(3),'corr',m.r.corr(m.r0).round(2))
