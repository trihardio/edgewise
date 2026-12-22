"""Cascade: evidence over all years, matched-volatility luck check, BTC instead of alts, December."""
from cascade import *
a=trades("mix","41-100",4,-.09,24); r=np.array([x[3][-1] for x in a]); y=np.array([T[x[0]].year for x in a]); day=np.array([T[x[0]].strftime("%Y-%W") for x in a])
for n,k in (("2020-21",y<2022),("2022-26",y>=2022),("2022-26 ex best 2",(y>=2022)&(r<np.sort(r[y>=2022])[-2]))): q=pd.Series(r[k]).groupby(day[k]).mean(); print(n,"n",k.sum(),"mean",round(100*r[k].mean(),2),"weeks",len(q),"t by week",round(q.mean()/q.std()*len(q)**.5,2))
# hours after the basket has already dropped 5-9% in 4 h, and hours within 5 days of a signal that are not signals
z=cum(SIG["mix"],4); rng=np.random.default_rng(2)
near=[]; mild=[]
for x in a:
    if T[x[0]].year<2022: continue
    c=np.arange(max(x[0]-120,30),min(x[0]+120,len(T)-30)); c=c[np.abs(c-x[0])>24]; near.append([path(t,"41-100",24)[2][-1] for t in rng.choice(c,12,replace=False)])
near=np.array(near); X=np.array([near[np.arange(len(near)),rng.integers(0,12,len(near))].mean() for _ in range(5000)]); act=r[y>=2022].mean(); print("same weeks, other hours: mean",round(100*near.mean(),2),"95th",round(100*np.percentile(X,95),2),"share of draws above the rule",(X>=act).mean())
f=0; 
for t in np.where((z<=-.05)&(z>-.09))[0]:
    if t>=f and T[t].year>=2022 and t<len(T)-30: mild.append(path(t,"41-100",24)[2][-1]); f=t+24
print("milder 5-9% falls: n",len(mild),"mean",round(100*np.mean(mild),2))
j=J["BTCUSDT"]; b=[float(op[x[2],j]/op[x[1],j]-1) for x in a if T[x[0]].year>=2022]; print("BTC over the same holds mean",round(100*np.mean(b),2))
d=daily(a)["2022":]; print("ex 2024",st(d[d.index.year!=2024]),"ex best trade 2024-12-20", round(100*np.prod(1+np.delete(r[y>=2022],np.argmax(r[y>=2022])))-100,1),"% total over 5 years; all",round(100*np.prod(1+r[y>=2022])-100,1))
