"""Hindsight-free check: all 68 facts go in, losers included. Each 1 January a machine keeps the facts whose past gross book
had |t| above a bar, takes the sign from the past, adds the ranks up with equal weight, and trades the next year."""
from ml import *
from v2 import *
P=Panel(); M=ML(P); tr=pd.read_parquet(HERE/'data/T_trend.parquet'); v2T=pd.read_parquet(HERE/'data/T_v2.parquet')
Zg={}
for c in M.feats:
    S=M.wide(M.X[:,M.feats.index(c)]); S=S.where(M.wide(M.L[c].to_numpy()).notna())
    T=sum(hold(fifths(P,S.where(P.uni(t))),10) for t in (40,80))/2; Zg[c]=pnl(P,T,0)
Zg=pd.DataFrame(Zg); Zg.to_parquet(HERE/'data/zoo_gross.parquet')
def chain(rule,cost=1,how='taker',ret=False,verbose=False):
    T=pd.DataFrame(0.,P.idx,P.cols)
    for y in range(2022,2027):
        past=Zg[str(START.date()):f'{y-1}-12-31']; past=past.where(past!=0)
        t=(past.mean()/past.std()*np.sqrt(past.notna().sum())).where(past.notna().sum()>180).dropna(); keep=rule(t)
        if verbose: print('  ',y,len(keep),' '.join(('+' if t[k]>0 else '-')+k for k in keep.index[:14]))
        w=np.sign(keep); X=(M.X[:,[M.feats.index(k) for k in keep.index]]@w.to_numpy()).astype(np.float32)
        # decide days from 25 days before the year, so the tranches held on 1 January follow the new facts too
        a=P.idx.searchsorted(pd.Timestamp(f'{y}-01-01',tz='UTC')); 
        S=M.wide(X).iloc[max(0,a-25):a+366]
        S=S.reindex(P.idx)
        Ty=0
        for q in (.1,.2,.3):
            for top in (40,80,100): Ty=Ty+fifths(P,S.where(P.uni(top)),q)
        Ty=Ty/9; Ty=sum(w_*hold(Ty,H) for H,w_ in HOLDS.items())
        sl=slice(a-1,min(a+365 if y%4 else a+366,len(P.idx))-1 if y<2026 else None); T.iloc[sl]=Ty.iloc[sl].to_numpy()
    return T
for nm,rule in {'t>1.5':lambda t:t[t.abs()>1.5].sort_values(key=abs,ascending=False),'t>2':lambda t:t[t.abs()>2].sort_values(key=abs,ascending=False),'top10':lambda t:t.sort_values(key=abs,ascending=False)[:10],'top20':lambda t:t.sort_values(key=abs,ascending=False)[:20],'all signs':lambda t:t}.items():
    T=chain(rule,verbose=nm=='t>2'); line('BLIND '+nm,pnl(P,T),'a10',"2022"); line('   maker',pnl_maker(P,T),'a10',"2022"); line('   + trend',pnl(P,T+tr),'a10',"2022"); T.astype(np.float32).to_parquet(HERE/f"data/T_blind_{nm.replace('>','').replace(' ','')}.parquet")
