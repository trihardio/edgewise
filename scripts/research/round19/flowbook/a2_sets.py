from ml import *
P=Panel(); M=ML(P); b=pnl(P,pd.read_parquet(HERE/'data/base_T.parquet'))
g=lambda x:x.mean()/x.std()*365**.5
def z(names,sg=1):   # mean of ranks, missing fact = neutral only if some of the group is there
    X=M.L[names]; return (sg*X.mean(axis=1)).to_numpy()
G={'tk7':z(['tk7']),'tkM':z(['tk3','tk7','tk14','tk28']),'nfM':z(['nf3','nf7','nf14','nf28']),'fu3':z(['fu3'],-1),'fuM':z(['fu1','fu3','fu7','fu14']and['fu1','fu3','fu7','fu14'],-1),
 'caM':z(['fu1','fu3','fu7','fu14','pr1','pr7','basis7'],-1),'ls':z(['ls_chg','ls7'],-1),'oi':z(['oi7','oi30'],-1),'crowd':z(['ls_chg','ls7','oi7','oi30','tta7'],-1),
 'floi':z(['flow_oi7','flow_oi28']),'fuchg':z(['fu_chg'],-1),'spot':z(['sp7','sp28']),'age':z(['age']),'high':z(['high90'])}
def norm(v): 
    return M.wide(v).rank(axis=1,pct=True).sub(.5)
N={k:norm(v) for k,v in G.items()}
def show(nm,parts,wts=None,log='a2',**kw):
    S=0; ok=None
    for i,k in enumerate(parts):
        w=1 if wts is None else wts[i]; S=S+w*N[k].fillna(0); ok=N[k].notna() if ok is None else ok|N[k].notna()
    S=S.where(ok&N['tk7'].notna()); T=book(P,S,**kw); x,tu=pnl(P,T,parts=True); x2=pnl(P,T,2)
    s=stat(x['2022':]); 
    print(f"{nm:26} 20-21 {g(x['2020-09':'2021']):5.2f} 22-23 {g(x['2022':'2023']):5.2f} 24-26 {g(x['2024':]):5.2f} | 22-26 {g(x['2022':]):5.2f} 2x {g(x2['2022':]):5.2f} cagr {s['cagr']:5.1f} dd {s['dd']:4.1f} to {tu['2022':].mean():.3f} c {x['2022':].corr(b['2022':]):.2f} | {years(x['2022':])}",flush=True)
    line_=stat(x['2022':]); csv.writer(open(HERE/'trials.csv','a',newline='')).writerow([log,nm,'2022','2026',*(round(line_[k],3) for k in ('sr','cagr','dd','vol')),years(x)])
    return T,x
if __name__=='__main__':
    for k in G: show(k,[k])
    for p in (['tk7','fu3'],['tkM','fu3'],['tkM','fuM'],['tkM','caM'],['nfM','caM'],['tkM','fu3','ls'],['tkM','fu3','oi'],['tkM','fu3','crowd'],['tkM','caM','crowd'],['tkM','fu3','ls','oi'],['tkM','fu3','fuchg'],['tkM','fu3','crowd','age'],['tkM','fu3','crowd','high'],['ls','oi'],['tkM','floi','fu3','crowd']): show('+'.join(p),p)
