"""Do the event trade lists replay as their books; netting only between trades of the same minute; cheaper slippage; 4-hour drawdown."""
from r2_net import *
import r3_cfg as C
def simA(E):
    """as simE, but sizes are shares of the book's money at entry (no division by equity growth), as the lab wrote exits."""
    k=S.searchsorted(pd.DatetimeIndex(E.ts),side='right')-1; ok=E.sym.isin(ix).values; cols=sorted(set(E.sym[ok])); jj={s:i for i,s in enumerate(cols)}; j=[ix[s] for s in cols]
    dW=np.zeros((len(S),len(cols)),'f4'); np.add.at(dW,(k[ok],E.sym[ok].map(jj).values),E.dw.values[ok]); w=np.zeros(len(cols)); g=np.zeros(len(S)); c=np.bincount(k,np.abs(E.dw)*E.rate,len(S))
    for i in range(len(S)): w=w+dW[i]; g[i]=w@r0[i,j]-w@fund[i,j]; w=w*(1+r0[i,j])
    return g,c,w
B=books(); G={b:B[b][0] for b in B}; m=S>=pd.Timestamp('2022'); days=pd.date_range('2022-01-01','2026-11-30')
for b in REF:
    if os.path.exists(L+f'E_{b}.parquet'):
        E=pd.read_parquet(L+f'E_{b}.parquet'); a=daily(simE(E)[0]-simE(E)[1]) if b in('lean',) else None; g,c,w=simA(E); d=daily(g-c); f=load(L+f'R_{b}.csv').reindex(days).dropna(); d=d.reindex(f.index); G[b]=g
        print(f"{b:9s} replay {100*((1+d).prod()**(365/len(d))-1):.1f}% file {100*((1+f).prod()**(365/len(f))-1):.1f}% corr {d.corr(f):.3f} weekly {d.resample('W').sum().corr(f.resample('W').sum()):.3f} left open {np.abs(w).sum():.2f} hours00 {np.mean(E.ts.dt.hour==0):.2f}"+(f" with equity drift corr {a.reindex(f.index).corr(f):.3f}" if a is not None else ''))
st0={b:pd.Timestamp(load(C.path(b)).reindex(days).dropna().index[0]) for b in B}
N=np.zeros(len(S)); 
for b in B: N+=(S>=st0[b])
N=np.maximum(N,1)
def run(q,strict=False,who=None):
    x=np.zeros((len(S),len(syms)),'f4'); s=np.zeros(len(S)); fr=np.zeros(len(S)); own={}
    for b in B:
        g,dW,j=B[b]; t=dW*((S>=st0[b])/N)[:,None]; tot=np.abs(t)@q[j]; s+=tot
        if strict and b not in D5:
            E=pd.read_parquet(L+f'E_{b}.parquet'); k=S.searchsorted(pd.DatetimeIndex(E.ts),side='right')-1; on=(pd.DatetimeIndex(E.ts)==S[k])&(E.sym.isin(ix)); u=np.zeros((len(S),len(syms)),'f4'); np.add.at(u,(k[on],E.sym[on].map(ix).values.astype(int)),E.dw.values[on]); u*=((S>=st0[b])/N)[:,None]; x+=u; fr+=np.maximum(tot-np.abs(u)@q,0)
        else: x[:,j]+=t
    n=np.abs(x)@q+fr; return s,n
import sys; sys.path[:0]=[R+'round16/p2_crypto',R+'round16/p2_data']; import lib
mm=np.array([lib.coin_class(s.split(':')[-1])=='meme' for s in syms]); 
def Q(alt,meme): return np.array([.0007 if s.split(':')[-1] in MAJ else .0005+(meme if k else alt) for s,k in zip(syms,mm)])
yr=lambda x:pd.Series(x[m],S[m]).groupby(S[m].year).sum().mul(100).round(2).tolist()
for t,a,me in (('claimed: 0.10% and 1% memes',1e-3,1e-2),('0.10% all small coins',1e-3,1e-3),('0.03% all small coins',3e-4,3e-4),('fee only plus 0.02%',2e-4,2e-4)):
    for strict in (False,True): s,n=run(Q(a,me),strict); print(f"{t:30s} strict={strict} cost {s[m].sum()/4.915*100:.2f} saves {(s-n)[m].sum()/4.915*100:.2f} {yr(s-n)}")
s,n=run(Q(1e-3,1e-2)); tot=sum(G[b]*(S>=st0[b])/N for b in B)-n; v=pd.Series(tot[m],S[m]); e=(1+v).cumprod(); dd=1-e/e.cummax(); print('4-hour replay: worst fall %.1f%% at %s'%(dd.max()*100,dd.idxmax()),'daily closes %.1f%%'%(100*(1-daily(tot)['2022':].add(1).cumprod()/daily(tot)['2022':].add(1).cumprod().cummax()).max())); d=daily(tot)['2022':]; print('replay account %.1f%% S%.2f'%(100*((1+d).prod()**(365/len(d))-1),d.mean()/d.std()*365**.5),'worst days',d.nsmallest(3).mul(100).round(1).to_dict())
