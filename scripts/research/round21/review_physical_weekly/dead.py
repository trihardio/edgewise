"""Farm Suppliers with the delisted names of round 19's survivor-free panel (2010 on): Potash, Agrium, Monsanto, Syngenta (ADR), Terra."""
from farm import *
U=H.parents[1]/"round19/us_factory/data"; z=np.load(U/"meta.npz"); days=pd.DatetimeIndex(z["days"].astype("datetime64[ns]")); ciks=np.array([str(c).lstrip("0") for c in z["ciks"]]); R=np.load(U/"R.npy",mmap_mode="r")
CK={"POT":"855931","AGU":"943003","MON":"1110783","SYT":"1123661","TRA":"722079","CF":"1324404","MOS":"1285785"}
a,r,rf=prices(); r=r.copy()
for t,c in CK.items():
    j=np.flatnonzero(ciks==c); x=pd.Series(np.array(R[:,j[0]],float),days) if len(j) else pd.Series(dtype=float)
    if not len(j): print(t,"not in panel"); continue
    L=int(z["LAST"][j[0]]); x=x.iloc[:L+1]; x=x[x.ne(0).idxmax():]; print(t,str(x.index[0])[:10],str(x.index[-1])[:10],"ann vol",round(x.std()*ANN,2),"max",round(x.max(),2),"min",round(x.min(),2), "corr with yahoo",round(x.corr(r[t]),3) if t in ("CF","MOS") else "")
    if t not in ("CF","MOS"): r[t]=x.reindex(r.index)
def go(bk,name,start="2010-06"):
    F=Farm(bk,a,r,rf); V=farm_versions(F.days); W={f"{b}~{k}":F.weight(v,b) for b in bk for k,v in V.items()}; P2=pd.DataFrame({k:F.pnl(w,2) for k,w in W.items()})
    w,p=rolling(W,P2,2000); y=F.pnl(lever(w,F.pnl,gross=F.gross))["2000":]; print(name,st(y[start:])[0]); return y
y0=go(BK,"as claimed"); B2={k:list(v) for k,v in BK.items()}; B2["fert3"]+=["POT","AGU","TRA"]; B2["fert8"]+=["POT","AGU","TRA"]; B2["chem"]+=["MON","SYT"]
y1=go(B2,"with dead names"); print(((1+y1).groupby(y1.index.year).prod()-(1+y0).groupby(y0.index.year).prod()).mul(100).round(1)["2010":"2019"].to_dict() if False else "")
y1.to_frame("ret").to_csv(D/"mine_farm_dead.csv")
