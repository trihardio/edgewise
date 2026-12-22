"""Rolling proof: every 1 January pick the book from earlier days only, trade it for the year, chain the years."""
from core import *
import itertools, sys
SETS={'live':['flow7','carry3'],'flow':['flowM'],'fc':['flowM','carryM'],'fco':['flowM','carryM','flowOI'],'fr':['flowM','crowd'],'fcr':['flowM','carryM','crowd'],'all':['flowM','carryM','crowd','flowOI']}
UN={'40+80':(40,80),'80':(80,),'40+80+150':(40,80,150)}
HO={'7+14':(7,14),'5+10+20':(5,10,20)}
def build(P,k):
    s,u,h,q=k; G=build.G=getattr(build,'G',None) or Sig(P); o=0
    for t in UN[u]:
        F=build.c.setdefault((s,t,q),None)
        if F is None: F=build.c[(s,t,q)]=fifths(P,G(SETS[s],t),q)
        for H in HO[h]: o=o+hold(F,H)
    return o/len(UN[u])/len(HO[h])
build.c={}
KEYS=list(itertools.product(SETS,UN,HO,(.1,.2,.3)))
def roll(X,start=2022,how='best',n=10):
    """X: candidates' daily returns (columns). Returns the chained series and what was chosen."""
    out,ch=[],{}
    for y in range(start,2027):
        past=X[str(START.date()):f'{y-1}-12-31']; sr=(past.mean()/past.std()).sort_values(ascending=False)
        pick=list(sr.index[:1 if how=='best' else n]); ch[y]=pick; out.append(X.loc[str(y),pick].mean(axis=1))
    return pd.concat(out),ch
if __name__=='__main__':
    P=Panel(); R1,R2,RM={}, {}, {}
    for k in KEYS:
        T=build(P,k); n='|'.join(map(str,k)); R1[n],R2[n],RM[n]=pnl(P,T),pnl(P,T,2),pnl_maker(P,T)
        if k[2]=='5+10+20' and k[1]=='80': build.c.clear() if len(build.c)>30 else None
    for nm,R in (('t1',R1),('t2',R2),('mk',RM)): pd.DataFrame(R).to_parquet(HERE/f'data/cand_{nm}.parquet')
    X,X2,XM=map(pd.DataFrame,(R1,R2,RM))
    with open(HERE/'trials.csv','a',newline='') as f:
        for n in X: s=stat(X[n]['2022':]); csv.writer(f).writerow(['a8',n,'2022','2026',*(round(s[k],3) for k in ('sr','cagr','dd','vol')),years(X[n])])
    t=pd.DataFrame({'past20-21':X[:'2021'].loc['2020-09':].apply(g),'22-26':X['2022':].apply(g)}); print(t['22-26'].describe().round(2).to_dict())
    print(t.groupby(lambda n:n.split('|')[0]).mean().round(2).T.to_string()); print(t.groupby(lambda n:n.split('|')[1]).mean().round(2).T.to_string()); print(t.groupby(lambda n:n.split('|')[3]).mean().round(2).T.to_string()); print(t.groupby(lambda n:n.split('|')[2]).mean().round(2).T.to_string())
    for how in ('best','avg'):
        x,ch=roll(X,how=how); 
        for y,c in ch.items(): print('  ',y,c[:3])
        line('ROLL '+how,x,'a8',"2022"); 
        for nm,Z in (('2x cost',X2),('maker',XM)): line(f'  {nm}',pd.concat([Z.loc[str(y),c].mean(axis=1) for y,c in ch.items()]),'a8',"2022")
    line('all candidates mean',X.mean(axis=1),'a8',"2022"); line('live book',X['live|40+80|7+14|0.2'],'a8',"2022")
