from core import *
B=Fut(); V=versions(dayset=B.days); W={k:B.weight(v) for k,v in V.items()}
P1=pd.DataFrame({k:B.pnl(w) for k,w in W.items()}); P2=pd.DataFrame({k:B.pnl(w,2) for k,w in W.items()})
s=lambda y:(y.mean()/y.std()*ANN); nz=lambda y:y[y.ne(0).idxmax():]
print(pd.DataFrame({k:[nz(P1[k]).index[0].year,s(nz(P1[k])),s(nz(P2[k])),s(P1[k][:"1994"]),s(P1[k]["1995":"2009"]),s(P1[k]["2010":"2017"]),s(P1[k]["2018":])] for k in P1},index="start sr sr2x to94 95_09 10_17 18_26".split()).T.round(2).to_string())
w,pick=rolling(W,P2,1995); full=lever(w,B.pnl); y=B.pnl(full)["1995":]; y2=B.pnl(full,2)["1995":]
a,yr=st(y,"rolling"); print(a); print((100*yr).round(0).astype(int).to_dict()); print(st(y2,"2x")[0])
allw=lever(sum(W[k].where(P2[k].ne(0).cumsum()>0) .fillna(0) for k in W)/len(W),B.pnl); print(st(B.pnl(allw)["1995":],"all, no choice")[0])
print({k:v for k,v in pick.items() if k in (1995,2005,2015,2026)})
print("gross",full.abs().sum(axis=1).describe().round(2).to_dict())
lab=pd.read_csv(H.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret
j=pd.concat([y,lab],axis=1).dropna(); print("lab file",st(lab)[0],"corr",round(j.corr().iloc[0,1],3)); y.to_frame("ret").to_csv(H/"data/mine_grain.csv")
