"""The switch without selling a stock: keep the books, short EIDO in New York against them (0.10% a side, borrow 2.5% a year less nothing earned on proceeds), size = past beta, always or only in weak regimes."""
from dial import *
from rot import SETS
F,Y,cash,idx=load(); R=rank(feats(F,Y)); SETS["all"]=list(R.columns.drop(["flow","flow60"])); B=books(idx)
e=pd.read_parquet(D/"y/EIDO.parquet")["Adj Close"]; e=e[e.index<="2026-12-21"].reindex(idx.union(e.index)).ffill().reindex(idx); re=e.pct_change(fill_method=None).fillna(0)
mix=B[["leaders","neural","trend","rescue"]].mean(axis=1)
def beta(b,n=250):  # weekly overlapping, three-day sums, to cover the different closing hours
    x,y=re.rolling(5).sum(),b.fillna(0).rolling(5).sum(); return (y.rolling(n).cov(x)/x.rolling(n).var()).clip(0,1.5)
print("weekly corr with EIDO",{k:round(float(((1+B[k].dropna()["2011":]).resample("W").prod()-1).corr((1+re).resample("W").prod()-1)),2) for k in B})
def run(b,h,lag=2):
    p=h.shift(lag).reindex(b.index).fillna(0); return b-p*re.reindex(b.index)-p*.025/243-p.diff().abs().fillna(0)*.001
X=F.X; G={"always":re*0+1,"below 200-day":(X<X.rolling(200).mean())*1.,"breadth<40%":(F.br50<.4)*1.}|{f"score {k} low":1-size(rank(R[c].mean(axis=1)),.3,.6,0,.25) for k,c in SETS.items()}
for n,b in (("mix",mix["2011-06":]),("leaders",B.leaders["2011-06":]),("trend",B.trend["2011-06":]),("event",B.event.dropna())):
    be=beta(B[n] if n!="mix" else mix); print("==",line(n,b),"avg beta",round(float(be[b.index[0]:].mean()),2)); 
    for g,w in G.items(): z=run(b,(w*be).fillna(0)); print(line("hedge "+g,z,b)[:92], {k:v for k,v in yrs(z).items() if k in (2013,2015,2018,2020,2026)})
    z=run(b,(G["always"]*0+.3)); print(line("hedge flat 30%",z,b)[:92])
