"""The seven sessions after round 16's last date (14 to 22 December 2026), read once, and the shape of the whole result. Writes the returns file."""
import csv, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from lib import G, D, HERE, RAW, build, stats, by_year
from nb import P, sh
from system import chain, pieces
from book import USE, simulate
R,R2=pd.read_pickle(D/"streams.pkl"); R,R2=R[:"2026-12-11"],R2[:"2026-12-11"]
_,ws=chain(R,use=USE); ps={}; Z={}
for t in ("NQ","ES"):
    f=D/f"grid_{t}_fresh.npz"
    if not f.exists(): build(t,[RAW/f"{t}_1m_2026.parquet",D/"sealed"/f"{t}_1m_fresh.parquet"],f)
    ps[t]=P(G(t,"2026-09-01",path=f))
    for k,(g,c) in pieces(ps[t]).items(): Z[f"{t}.{k}"]=(g-c)["2026-12-14":]
Z=pd.DataFrame(Z); print((Z*1e4).round(0).astype(int).to_string())
print("fresh sums bp",(Z.sum()*1e4).round(0).astype(int).to_dict())
F=simulate(ps,ws,1e5,1,True,"2026-12-14"); print("book, fresh, % a day",(F*100).round(2).tolist(),"sum",round(F.sum()*100,2))
full={k:P(G(k,None,"2026-12-12")) for k in ("NQ","ES")}
r=simulate(full,ws,1e5,1); x=pd.concat([r,F]); x.index.name="date"; x.rename("ret").round(8).to_csv(HERE/"returns_nasdaq_day_book.csv")
r2=chain(R,use=USE,Rc=R2)[0]
def g(s): s=s[s!=0]; return round((s>0).mean()*100,1)
wk=(1+x).resample("W-FRI").prod()-1; mo=(1+x).resample("ME").prod()-1; q=(1+x).resample("QE").prod()-1
print("green days",g(x),"weeks",g(wk),"months",g(mo),"quarters",g(q),"worst day",round(x.min()*100,2),"worst month",round(mo.min()*100,2),"avg green",round(x[x>0].mean()*100,2),"avg red",round(x[x<0].mean()*100,2))
print("all",stats(x)); print("2023-26",stats(x["2023":])); print("2x costs",stats(r2),"2023-26",stats(r2["2023":])); print("without 2020",stats(x["2021":]))
s=x.sort_values(ascending=False); print("without best 10 days mean bp",round(s.iloc[10:].mean()*1e4,2),"of",round(x.mean()*1e4,2),"| best 25 out",round(s.iloc[25:].mean()*1e4,2),"| 50 out",round(s.iloc[50:].mean()*1e4,2))
b=np.array([stats(pd.Series(x.to_numpy()[np.concatenate([np.arange(i,i+10)%len(x) for i in np.random.default_rng(k).integers(0,len(x),len(x)//10)])],x.index[:len(x)//10*10]))["dd"] for k in range(1000)])
print("shuffled blocks: median worst fall",np.median(b),"5% case",np.quantile(b,.05))
csv.writer(open("trials.csv","a",newline="")).writerow(["fresh","frozen book on 14-22 December 2026","","",1])
