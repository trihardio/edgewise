"""Is the venue trade list the corrected book's? Saving when one book (or a set) may not cancel with the others."""
from r2_net import *
import r3_cfg as C, sys
E=pd.read_parquet(L+'E_venue.parquet'); 
big=E[(E.dw<-.07)]; ex=E[E.dw>.03]
h=[]
for s,t in zip(big.sym,big.ts):
    n=ex[(ex.sym==s)&(ex.ts>t)].ts; 
    if len(n): h.append((t.year,(n.min()-t).total_seconds()/86400))
h=pd.DataFrame(h,columns=['y','d']); print('venue hold days by year: median, max, entries',h.groupby('y').d.agg(['median','max','size']).round(1).to_dict('index'))
sys.path[:0]=[R+'round16/p2_crypto',R+'round16/p2_data']; import lib
mm=np.array([lib.coin_class(s.split(':')[-1])=='meme' for s in syms]); q1=rates(False); q2=np.where(mm,.0105,q1)
B=books(); days=pd.date_range('2022-01-01','2026-11-30'); m=S>=pd.Timestamp('2022'); s0={b:pd.Timestamp(load(C.path(b)).reindex(days).dropna().index[0]) for b in B}
N=np.maximum(sum((S>=s0[b]).astype(int) for b in B),1); a={b:((S>=s0[b])/N)[:,None] for b in B}; X=np.zeros((len(S),len(syms)),'f4')
for b in B: X[:,B[b][2]]+=B[b][1]*a[b]
def yr(v): return round(v[m].sum()/4.915*100,2),pd.Series(v[m],S[m]).groupby(S[m].year).sum().mul(100).round(2).tolist()
for q,t in ((q2,'1% memes'),(q1,'0.15%')):
    tot=sum((np.abs(B[b][1]*a[b])@q[B[b][2]]) for b in B); base=tot-np.abs(X)@q; print(t,'all',yr(base))
    for b in B:
        x=X.copy(); x[:,B[b][2]]-=B[b][1]*a[b]; own=np.abs(B[b][1]*a[b])@q[B[b][2]]; print('   without',b,yr(tot-own-np.abs(x)@q))
g0=np.abs(X).sum(1); print('hours of trading share',pd.Series(g0[m],S[m]).groupby(S[m].hour).sum().div(g0[m].sum()).round(3).to_dict())
sv=pd.Series((sum((np.abs(B[b][1]*a[b])@q2[B[b][2]]) for b in B)-np.abs(X)@q2)[m],S[m]).groupby(S[m].normalize()).sum(); print('days with a saving',(sv>1e-9).sum(),'of',len(sv),'top 10 days hold',round(sv.nlargest(10).sum()/sv.sum(),3))
