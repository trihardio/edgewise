"""Final numbers of 'Filing Drift, fresh news only': rolling procedure with the freshness limit chosen from the past, fixed limit, costs, trades, luck, returns files."""
from us import *
import fd; from hedge import hedge, full, FEE
L,_=fd.load(); B=fd.book(L); own=np.nan_to_num(np.load(D/"rel_age.npy"),nan=-1); NS=(99,2,3,4,6,11); G={c:{n:fd.grid(B,L,own<n,cost=c) for n in NS} for c in (1.,2.)}; rows=[]
def nested(G,first=2016,top=5):
    """each January: for every limit the chain of the past (best five of 54 chosen year by year) - the limit with the best past Sharpe trades the next year with its own best five"""
    ch={n:chain(M,pick(M,first=2015)) for n,(M,I) in G.items()}; mean={n:M.mean(0) for n,(M,I) in G.items()}; o,v,c=np.zeros(T),np.zeros(T),{}
    for Y in range(first,2027):
        m=(yr>=2014)&(yr<Y); s={n:mean[n][m].mean()/mean[n][m].std() for n in NS}; b=max(s,key=s.get); c[Y]=b; k=pick(G[b][0],first=Y,last=Y)[Y]; o[yr==Y]=G[b][0][k][:,yr==Y].mean(0); v[yr==Y]=G[b][1][k][:,yr==Y].mean(0)
    return o,v,c
def pack(G): r,v,c=nested(G); r5,v5,_=nested(G,2015); return r,v,c,hedge(r5,v5)[0]
base=G[1.][99]; b=chain(base[0],pick(base[0])); hb=hedge(*full(*base))[0]; show("paper's book",b); show("     hedged, measured borrow",hb)
r,v,c,h=pack(G[1.]); q=show("ROLLING, limit chosen each January",r); print("     ",c,dl(r,b)); qh=show("     hedged",h); print("     ",dl(h,hb)); r2,_,_,h2=pack(G[2.]); show("     2x costs",r2); show("     2x costs hedged",h2); print("invested",v[yr>=2016].mean().round(2),"green days, weeks, months, worst day",np.round(q["green"],1),"hedged",np.round(qh["green"],1)); rows.append(["final","nested limit",q["cagr"],q["sh"],""])
f=G[1.][3]; rf,vf=chain(f[0],pick(f[0]),f[1]); hf=hedge(*full(*f))[0]; show("fixed: 3 sessions",rf); show("     hedged",hf); show("     hedged without its best year's neighbours 2025-26",hf,"2016-01-01"); hc=hedge(*full(*f),credit=1.,trade=.0002,fee=np.maximum(FEE-.0079,0.))[0]; show("     short through index futures",hc)
b15=chain(base[0],pick(base[0],top=15)); show("best 15 of 54, no limit (control for averaging more)",b15)
e=L["ok"]&(own<3)&(L["mc"]>=5e7)&(L["mc"]<3e8); k=np.flatnonzero(e&(L["g"]>.98)); a,iv,t=B.run(k,21,20,log=True); show("simple form: $50-300m, .98, 21 sessions, 20 names",a); m=np.isfinite(t)&(yr[np.maximum(L["i"],0)]>=2016); x=t[m]; print("trades",len(x),"win",(x>0).mean().round(3),"mean",x.mean().round(4),"median",np.median(x).round(4),"loss when wrong",x[x<0].mean().round(3),"gain when right",x[x>0].mean().round(3),"buying days",len(np.unique(L["i"][m])))
rng=np.random.default_rng(5); pool=np.flatnonzero(e&np.isfinite(L["g"])); mo=L["i"]//21; cnt=pd.Series(mo[k]).value_counts(); by={u:pool[mo[pool]==u] for u in cnt.index}; z=[]
for _ in range(200): kk=np.concatenate([rng.choice(by[u],min(n,len(by[u])),replace=False) for u,n in cnt.items()]); z.append(stats(B.run(kk,21,20,score=rng.random(len(L["g"])))[0]))
print("200 random pickers of fresh reports, same months, fills, costs: mean",np.mean([u["cagr"] for u in z]).round(1),"best",max(u["cagr"] for u in z).round(1),"| real",stats(a)["cagr"].round(1))
X=np.c_[np.ones((yr>=2016).sum()),IWM[yr>=2016],SPY[yr>=2016]]
for nm,s in (("rolling",r),("rolling hedged",h),("fixed 3",rf),("fixed 3 hedged",hf)): y=s[yr>=2016]-TB[yr>=2016]; w=np.linalg.lstsq(X,y,rcond=None)[0]; e_=y-X@w; se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*e_.var()); print(nm,"beta IWM, SPY",w[1:].round(2),"beyond the market a year",(w[0]*25200).round(1),"t",(w[0]/se[0]).round(1))
save("filing_drift_fresh",r); save("filing_drift_fresh_hedged",h); save("filing_drift_paper_base",b); save("filing_drift_paper_base_hedged",hb); save("filing_drift_fresh3_hedged_fixed",hf); np.savez(D/"final_fd.npz",r=r,h=h,rf=rf,hf=hf,b=b,hb=hb,v=v); trial(rows)
