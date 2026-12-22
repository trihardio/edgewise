from a2_sets import *; from opt import *
def comp(parts,top=100,u=None):
    U=P.uni(top); S=0
    for k in parts:
        S=S+pct(N[k],U).fillna(0)
    return S.where(U&N['tk7'].notna())
def rep(nm,T,log='a3'):
    x,tu=pnl(P,T,parts=True); x2=pnl(P,T,2); s=stat(x['2022':])
    print(f"{nm:34} 20-21 {g(x['2020-09':'2021']):5.2f} 22-23 {g(x['2022':'2023']):5.2f} 24-26 {g(x['2024':]):5.2f} | 22-26 {g(x['2022':]):5.2f} gross {g(pnl(P,T,0)['2022':]):5.2f} 2x {g(x2['2022':]):5.2f} cagr {s['cagr']:5.1f} dd {s['dd']:4.1f} v {s['vol']:4.1f} to {tu['2022':].mean():.3f} | {years(x['2022':])}",flush=True)
    csv.writer(open(HERE/'trials.csv','a',newline='')).writerow([log,nm,'2022','2026',*(round(s[k],3) for k in ('sr','cagr','dd','vol')),years(x)]); return x
if __name__=='__main__':
    rep('fifths base',pd.read_parquet(HERE/'data/base_T.parquet'))
    for p in (['tk7','fu3'],['tkM','fuM'],['tkM','floi','fu3','crowd']):
        for top in (60,100):
            S=comp(p,top)
            for K in (0,1,3):
                T=neutral(P,S,K); rep(f"{'+'.join(p)} t{top} K{K} hold10",hold(T,10))
        lin=S.div(P.vol.clip(lower=.01)); lin=lin.sub(0); 
