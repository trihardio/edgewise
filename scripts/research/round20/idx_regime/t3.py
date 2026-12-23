"""EIDO (New York) as the vehicle: state known at Jakarta's close and New York's close of t, filled at New York's open of t+1. 0.10% a side (0.05% fee, half a spread, slippage), 2% a year borrow when short.
Also filled at New York's open of the same date t for states made only of Jakarta data (Jakarta shuts 4 to 5 hours before New York opens)."""
from rg import *
F,Y,cash,idx=load(); S=pd.read_parquet(D/"states.parquet").astype(float); fam=pd.read_csv(D/"fam.csv",index_col=0).iloc[:,0]
e=pd.read_parquet(D/"y/EIDO.parquet"); e=e[e.index<="2026-12-21"]; k=e["Adj Close"]/e.Close; o,c=e.Open*k,e["Adj Close"]
irx=pd.read_parquet(D/"y/_IRX.parquet").Close.reindex(e.index).ffill().shift(1)/100/252
print("open==prev close",round(float((e.Open==e.Close.shift(1)).mean()),3),"dollar volume m",(e.Close*e.Volume/1e6).groupby(e.index.year).median().round(1).to_dict())
W=S.reindex(S.index.union(e.index)).ffill(limit=5).reindex(e.index)          # state at New York's date: last Jakarta row dated <= that date
def run(W,lag,short=False,side=.001):
    P=(2*W-1 if short else W); a=P.shift(lag+1).fillna(0); b=P.shift(lag).fillna(0)       # a held overnight into the open, b from the open
    on=o/c.shift(1)-1; it=c/o-1; cs=lambda p:(1-p.clip(lower=0)).mul(irx,axis=0)*.5       # half the bill yield on idle cash overnight and by day
    r=a.mul(on,axis=0)+b.mul(it,axis=0)-(b-a).abs()*side-(b<0)*.02/252+(1-b.abs()).mul(irx,axis=0)
    return r.fillna(0)
base=(c.pct_change().fillna(0))["2011":]; print("EIDO hold",met(base),yrs(base))
for tag,lag,sh in (("flat",1,0),("short",1,1),("flat same-day",0,0),("short same-day",0,1)):
    R=run(W,lag,sh)["2011":]; ok=(W["2011":].notna().mean()>.75)
    if lag==0: ok&=fam.isin(["price","breadth","stress","flow"]).reindex(W.columns)&~W.columns.str.startswith("LQD")
    M=mets(R.loc[:,ok]); M["e"]=mets(R.loc[:"2018",ok]).sh; M["l"]=mets(R.loc["2019":,ok]).sh; M["on"]=W["2011":].mean(); M["fam"]=fam
    print("==",tag,"median Sharpe",round(M.sh.median(),2),"positive",round((M.cagr>0).mean(),2),"early/late rank corr",M.e.corr(M.l,"spearman").round(2)); print(M.sort_values("sh",ascending=False).head(7).round(2).to_string())
    print(M.loc[[x for x in ("X>ma200","br50e1>0.4","br50e1>0.5","br50e10>0.5") if x in M.index]].round(2).to_string(header=False)); print(M.groupby("fam").sh.median().round(2).to_dict())
