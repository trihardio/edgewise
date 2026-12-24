import sys;sys.path.insert(0,"scripts/research/round21/review_calm_coins")
from sim import *
m=M("all"); f=m.D["fund"].values; q=m.D["qv"].values; H=m.H; L=m.D["low"].values
B=[(90,100,.4,.5,"bull"),(180,100,.4,.5,"bull"),(90,200,.4,.5,"bull"),(180,100,.2,.5,"bull"),(30,100,.4,.5,"bull")]
tot=np.zeros((7,len(m.cols))); nf=fl=n=0; lo={}; nfs=[]
for v in B:
    m.by=np.zeros((7,len(m.cols))); m.held=[]; m.version(*v); tot+=m.by/4/len(B)
    for t,k,up in m.held:
        n+=len(k); b=np.isnan(f[t][k]); nf+=b.sum(); fl+=(H[t][k]==L[t][k]).sum()
        nfs+=[(m.idx[t].year,m.cols[j]) for j in k[b]]
        for j in k[up]: lo[m.cols[j]]=lo.get(m.cols[j],0)+1
print("held coin-days",n,"without funding",nf,"flat bars held",fl); print(pd.Series(nfs).value_counts().head(12).to_dict() if nfs else "")
print("most held longs",sorted(lo.items(),key=lambda x:-x[1])[:45])
p=pd.DataFrame(tot*100,columns=m.cols,index=range(2020,2027)); s=p.loc[2022:]; z=s.sum(); print("sum of coin P&L 2022-26, points",round(z.sum(),1),"best",z.nlargest(12).round(1).to_dict(),"worst",z.nsmallest(12).round(1).to_dict())
print("without best 10 coins",round(z.sum()-z.nlargest(10).sum(),1),"best coin per year",{y:(s.loc[y].idxmax(),round(s.loc[y].max(),1),round(s.loc[y].sum(),1)) for y in s.index})
m.by=None; bad=(H==L)&(q>0); y=m.idx.year; print("flat bars with volume",{int(a):int(bad[y==a].sum()) for a in range(2020,2027)}, "flat with none",{int(a):int(((H==L)&~(q>0))[y==a].sum()) for a in range(2020,2027)})
b=m.D["close"]["BTCUSDT"]; g=pd.Series(m.bull,m.idx); print("bull days by year",g.groupby(y).mean().round(2).to_dict(),"spells since 2022",int((g&~g.shift(1,fill_value=False))["2022":].sum()),"last bull decision day",g[g].index[-1].date())
