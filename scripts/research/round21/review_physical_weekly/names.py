"""Farm Suppliers held name by name: drift, daily return to equal weights paid for, wider costs and borrow for the small names; and other name lists."""
from farm import *
a,r,rf=prices(); SMALL={"LXU","AVD","TITN","LNN","IPI","UAN","ICL","SQM","SMG","CNH"}
def run_names(bk,small=(.004,.002,.0015),borrow_small=.03,label="",hard=1.,every=1):
    F=Farm(bk,a,r,rf); V=farm_versions(F.days); W={f"{b}~{k}":F.weight(v,b) for b in bk for k,v in V.items()}; P2=pd.DataFrame({k:F.pnl(w,2) for k,w in W.items()}); w,_=rolling(W,P2,2000); q=lever(w,F.pnl,gross=F.gross)
    plain=F.pnl(q)["2000":]; h=q.shift(2).fillna(0); R=F.r; names=sorted({x for v in bk.values() for x in v if x in R})
    T=pd.DataFrame(0.,F.days,names)
    for b,v in bk.items():
        v=[x for x in v if x in R]; lv=R[v].notna(); T[v]=T[v].add(lv.div(lv.sum(axis=1).replace(0,np.nan),axis=0).fillna(0).mul(h[b],axis=0))
    spy=-(h*F.BE.shift(2).fillna(0)).sum(axis=1); T["SPY"]=spy; X=R[names+["SPY"]].fillna(0); yr=F.days.year
    c=pd.DataFrame({n:(np.where(yr<2005,small[0],np.where(yr<2012,small[1],small[2])) if n in SMALL else np.where(yr<2005,.001,.0005) if n!="SPY" else np.full(len(yr),.0002)) for n in T},F.days)
    drift=T.shift(1)*(1+X.shift(1)); tr=(T-drift.fillna(0)).abs(); bo=pd.Series({n:(borrow_small if n in SMALL else .005) for n in T})/252
    base=(T*X.sub(rf.reindex(F.days).fillna(0),axis=0)).sum(axis=1); cost=(tr*c).sum(axis=1)+(T.clip(upper=0).abs()*bo).sum(axis=1)
    y=(base-cost)["2000":]; y2=(base-2*cost)["2000":]; print(label,"| flat 0.08%:",st(plain)[0]["sr"],st(plain)[0]["cagr"],"| name by name",st(y)[0],"2x",round(float(y2.mean()/y2.std()*ANN),2),"turnover x",round(tr["2000":].sum(axis=1).mean()*252,1),"cost %/y",round(100*cost["2000":].mean()*252,2),flush=True); return y
y=run_names(BK,label="claimed lists"); print((100*((1+y).groupby(y.index.year).prod()-1)).round(0).astype(int).to_dict()); y.to_frame("ret").to_csv(D/"farm_names.csv")
run_names({"f":"CF MOS NTR IPI".split(),"m":"DE AGCO".split()},label="only the names of the first look")
run_names({"f":"ICL UAN LXU SQM".split(),"m":"CNH TITN LNN".split(),"c":BK["chem"]},label="only the names added afterwards")
run_names({"f":"CF MOS NTR IPI".split(),"m":"DE AGCO CNH".split(),"c":"FMC CTVA SMG".split()},label="large names, all three trades")
B=Fut(); g=pd.read_csv(H.parent/"physical_weekly/returns_grain_flow.csv",parse_dates=["date"]).set_index("date").ret; print("corr with grain flow",round(y.corr(g),2))
