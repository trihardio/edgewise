"""Last checks for the report: the live version before 2004, and engine B against its own time-shifted book."""
from final import *
r=(setu(BASE,C5),run_open(ens.cap_book((fam["dm"]+fam["dip"])/2,3,.6))[0])[1]; log([("extra","dm+dip k3 fixed","1997",st(r,"1997"))])
print("live version 1997-2003",st(r,"1997","2003"),"| 2004+ fixed",st(r,"2004"),"| 1997+",st(r,"1997"),"halving odds 10y",half(r["1997":],10))
wB,rB,_=chainB(); g=np.random.default_rng(11); n=len(wB["2015":]); o=[]
for i in range(200):
    s=int(g.integers(60,n-60)); b=wB["2015":]; z=st(run_open(pd.DataFrame(np.roll(b.to_numpy(),s,axis=0),b.index,b.columns))[0],"2018"); o.append((z["cagr"],z["sh"]))
o=np.array(o); z=st(rB,"2018"); print("B",z,"shifted cagr 5/50/95",np.percentile(o[:,0],[5,50,95]).round(1),"share>=",(o[:,0]>=z["cagr"]).mean(),"sharpe",np.percentile(o[:,1],[5,50,95]).round(2),(o[:,1]>=z["sh"]).mean())
w1=wB.rename(columns={"TQQQ":"NDX","SOXL":"SOX","UPRO":"SPX","TMF":"LTB","UGL":"GLD"}); print("B at 1x funds",st(run_open(w1)[0],"2018"),"mean w",wB["2018":].mean().round(2).to_dict())
print("QQQ years",years(R["NDX"]["2004":]).tolist()); print("B underwater",end=" "); e=(1+rB["2018":]).cumprod(); u=e<e.cummax(); print(int(u.groupby((~u).cumsum()).sum().max()),"worst day",round(rB["2018":].min()*100,1)); d=1-e/e.cummax(); print(d.idxmax().date())
e=(1+rA["2004":]).cumprod() if 0 else (1+pd.read_csv(HERE/"returns_leveraged_engine_A.csv",index_col=0,parse_dates=True).ret).cumprod(); d=1-e/e.cummax(); print("A trough",d.idxmax().date(),d.groupby(d.index.year).max().mul(100).round(0).astype(int).to_dict())
