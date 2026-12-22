"""Cents of edge before costs for the first outcome (win rate minus fill), one draw an event, by price, by year, by fee family."""
from pm_c2show import *
import sys
r=wk(sys.argv[1] if len(sys.argv)>1 else "data/pm_weekly.parquet"); MV=int(sys.argv[2]) if len(sys.argv)>2 else 0; r=r[r.moves>=MV]; r=r[(r.p1>.02)&(r.p1<.98)]; b=[.02,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98]
def tab(x,nm):
    x=x.sample(frac=1,random_state=2).groupby(['ev']).head(2);e=x.win-x.p1;o=[]
    for lo,hi in zip(b,b[1:]):
        z=e[(x.p0>=lo)&(x.p0<hi)];o.append(f"{z.mean()*100:5.1f}/{z.mean()/z.std()*len(z)**.5:4.1f}" if len(z)>60 else '    -    ')
    print(f"{nm:14s}{len(x):6d}",' '.join(o))
print(' '*20,' '.join(f"{x:9.2f}" for x in b[:-1]))
for sp in(False,True):
    q=r[r.sport==sp]
    for a,c in((0,3),(3,10),(10,30),(30,120)): tab(q[(q.H>=a)&(q.H<c)],f"{'sport' if sp else 'other'} {a}-{c}d")
q=r[~r.sport]
for y in(2024,2025,2026): tab(q[(q.y==y)&(q.H<45)],f"other {y}")
for k in q.fee.value_counts().index[:8]: tab(q[(q.fee==k)&(q.H<45)],k[:14])
tab(q[q.neg&(q.H<45)],'multi-way');tab(q[~q.neg&(q.H<45)],'stand-alone')
