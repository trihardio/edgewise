import numpy as np, pandas as pd, bt
D=bt.Data("sealed"); tr=pd.read_csv(bt.H/"cache/sealed_base_trades.csv",parse_dates=["t","out"]); tr["net"]=tr.fund+tr.gap-tr.cost
print(tr[tr.why=="dead"][["t","out","sym","n","fund","gap","g_out","net"]].round(3).to_string(index=False))
print("top gap"); print(tr.nlargest(8,"gap")[["t","out","sym","why","n","fund","gap","g_out"]].round(3).to_string(index=False))
print("low"); print(tr.nsmallest(6,"net")[["t","out","sym","why","n","fund","gap","g_out","ratio"]].round(3).to_string(index=False))
print(tr.groupby("why")[["fund","gap","cost","net"]].sum().round(0).to_string())
pl,sh,sl=(np.load(bt.H/f"cache/sealed_{k}.npy",mmap_mode="r") for k in ("pl","sh","sl"))
have=set(map(tuple,pd.read_csv(bt.H.parents[1]/"round17/gap/cache/m1b.log.csv")[["sym","day"]].astype(str).to_numpy()))
n=pd.DatetimeIndex(D.idx); need=set(); tot=0
for r in tr.itertuples():
    j=D.syms.index(r.sym); a,b=n.searchsorted(r.t),n.searchsorted(r.out)+1
    x=pl[a:b,j]<.985*sh[a:b,j]
    days=set(n[a:b][x].strftime("%Y-%m-%d")); tot+=len(set(n[a:b].strftime("%Y-%m-%d"))); need|={(r.sym,d) for d in days}
print("held coin-days",tot,"bars allow a gap",len(need),"not on disk",len(need-have))
y=pd.DataFrame(sorted(need-have),columns=["sym","day"]); y.to_csv(bt.H/"cache/unseen_days.csv",index=False); print(y.day.str[:4].value_counts().to_dict())
