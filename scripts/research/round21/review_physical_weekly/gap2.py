"""Is the reviewer's own book understated by its 'live' mask, which sells a market on a day whose return is missing?"""
from core import *
B=Fut(); V=versions(dayset=B.days); s=lambda y:round(float(y.mean()/y.std()*ANN),2); lab=pd.read_csv(H.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret
first=B.r.notna().idxmax(); print("missing-return days since 1995 by market",{m:int(B.r[m]["1995":].isna().sum()) for m in MK},"mask flips off",int(((~B.live)&B.live.shift(1).fillna(False))["1995":].sum().sum()))
def go(nm,save=False,**a):
    W={k:B.weight(v) for k,v in V.items()}; P2=pd.DataFrame({k:B.pnl(w,2) for k,w in W.items()}); w,_=rolling(W,P2,1995,**a); q=lever(w,B.pnl); y=B.pnl(q)["1995":]; c=(B.pnl(q,0)-B.pnl(q,1))["1995":]
    a_,yr=st(y); print(nm,a_,"2x",s(B.pnl(q,2)["1995":]),"cost %/y",round(100*c.mean()*252,2),"turnover x",round(q.shift(2).diff().abs().sum(axis=1)["1995":].mean()*252,1),"corr",round(y.corr(lab),3),"since 15 Jul 2025 %",round(100*((1+y["2025-07-15":]).prod()-1),1),flush=True)
    if save: print((100*yr).round(0).astype(int).to_dict()); y.to_frame("ret").rename_axis("date").to_csv(D/"mine_grain_fixed.csv")
go("as frozen"); B.live=pd.DataFrame({m:B.days>=first[m] for m in MK},index=B.days); go("held through missing days",True); go("same, all versions",share=1.)
