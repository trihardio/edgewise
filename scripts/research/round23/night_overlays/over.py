"""The overlays as daily series, a share of the US money, net of bills on the cash they use, borrowing, hedge and its fund fee; cut on days when the account has no margin left for them.
make(name, size, small, cost) -> dict(ret, L, h, used_day, k). small: margin a broker asks for small companies, 0.5 or 1."""
from kept import *
OV=np.load(O/"data/ov_all.npz"); assert (OV["days"]==days).all(); nt=np.r_[0,np.diff(days).astype(int)]; r1=lambda x:np.r_[0,x[:-1]]
RS=O.parents[1]
def fr(p):
    d=pd.read_csv(RS/p); s=pd.Series(d.iloc[:,1].to_numpy(float),pd.to_datetime(d.iloc[:,0],utc=True).dt.tz_localize(None).dt.normalize()); return s.reindex(DI).fillna(0).values
NIGHT=lambda small: WE*.9+WD*(small*USE.lots+.3*USE.hedge+.5*USE.session).values              # evening: Engine A, small companies, TWM, Session Reports
DAY=lambda small: WE*.9+WD*(small*USE.lots+.3*USE.hedge+.5*USE.report+.5*USE.session).values
CASHF=WD*FREE
KS=None
def stock(name,cost=1.,**k):
    """gross return over bills of the long side, long share and hedge share of a book run at one times the US money (before borrowing)"""
    c=int(cost)+(2 if k.get("auc") else 0)
    if name in ("over5","over72"):
        n="five" if name=="over5" else "all"; L=r1(OV[f"v_{n}{c}"]); p=OV[f"r_{n}{c}"]-TB; idx,sm=iwm,True
        if k.get("careful"): z=np.load(O/"data/careful.npz"); j=f"{k['careful']}_{int(cost)}"; L=r1(z["v_"+j]); p=z["r_"+j]-TB
        if k.get("shuffle") is not None: z=np.load(O/"data/luck.npz"); j=k["shuffle"]; L=r1(z[f"v{j}"]); p=z[f"r{j}"]-TB
    elif name.startswith("kept"):
        q=keep(RDk,k.get("Hs",(3,5,10,21)),0,cost,spread=0.); L=q["L"]*WD; p=(q["ret"])*WD; idx,sm={"keptS":spy,"keptI":iwm,"keptH":(spy+iwm)/2}[name],False
    return p,L,idx,sm
def make(name,size=1.,small=.5,cost=1.,hr=1.,cap=9.,spread=.015,noborrow=False,hf=None,dayfirst=0.,**k):
    p,L,idx,sm=stock(name,cost,**k); L=L*size; p=p*size; f=np.minimum(1,cap/np.maximum(L,1e-9)); L,p=L*f,p*f; hh=hr*(np.ones(T) if hf is None else r1(hf)); m=(small if sm else .5)+.3*hh; room=np.maximum(0,1-r1(NIGHT(small))); x=np.minimum(1,room/np.maximum(L*m,1e-9))
    if noborrow: x=np.minimum(x,r1(CASHF)/np.maximum(L*(1+hh/2),1e-9))
    if dayfirst: x=np.minimum(x,np.maximum(0,1-dayfirst-r1(NIGHT(small)))/np.maximum(L*((small if sm else .3)+.3*hh),1e-9))
    x=np.where(L>0,x,1.); L,p=L*x,p*x; h=hh*L; bor=np.maximum(0,L+h/2-r1(CASHF)); dk=np.abs(np.diff(np.r_[1,x]))*L
    ret=p-h*(idx-TB)-(h*.0045+bor*spread)*cost*nt/365-np.abs(np.diff(np.r_[0,h]))*.00025*cost-dk*.004*cost
    return dict(ret=ret,L=L,h=h,bor=bor,k=x,day=L*((small if sm else .3)+.3*hh))
def series(name,size=1.,cost=1.,small=.5,**k):
    """books known only by their returns: overnight pairs, shield with a market hedge from the past year, Report Week, Echo (day)"""
    if name=="ovn": g=fr("round22/review_ndx_stocks_in_play/returns_overnight_auction_pairs_corrected.csv"); c2=.265 if cost==2 else 0; ret=(g-TB)*size-size*c2*nt/365-size*.5*.015*nt/365; L=np.where(g!=0,size*.5,0); return dict(ret=ret,L=L,h=L,bor=L,k=np.ones(T),day=np.zeros(T))
    if name=="shield":
        g=fr("round20/review_us_arb/returns_snapback_shield_rebuilt.csv")-TB; hy=fr_px("HYG"); X=pd.DataFrame(dict(g=g,s=spy-TB,h=hy-TB)); v=X.rolling(252).cov().shift(3); vv=v.loc[(slice(None),["s","h"]),["g","s","h"]].values.reshape(T,2,3); B=np.zeros((T,2))
        for t in range(260,T):
            if np.isfinite(vv[t]).all(): B[t]=np.linalg.solve(vv[t][:,1:]+1e-9*np.eye(2),vv[t][:,0])
        B=np.clip(B,0,1); hs=B[:,0]; hh=B[:,1]; L=np.where(g!=0,.95,0)*size; ret=size*(g-hs*(spy-TB)-hh*(hy-TB))-(size*(hs+hh)*(.0045)+np.maximum(0,L+size*(hs+hh)/2-r1(CASHF))*.015)*nt/365-(size*(.04 if cost==2 else 0)+size*.0)*nt/365
        return dict(ret=ret,L=L,h=size*(hs+hh),bor=np.maximum(0,L-r1(CASHF)),k=np.ones(T),day=(.5*L+.3*size*(hs+hh)))
    if name=="repweek": g=fr("round22/review_refill/returns_report_week_hedged_one_account.csv")-TB; ret=size*g-size*(.04 if cost==2 else 0)*nt/365-size*.6*.015*nt/365; L=np.ones(T)*.75*size; return dict(ret=ret,L=L,h=L,bor=L*.6,k=np.ones(T),day=L*.6)
NQ=O.parent/"review_nq_shares"
def night(size=1.,cost=1.,small=.5,other=None,bp=0.,mode="vote",theta=.25,mg=.5,spread=.015):
    """QQQ from the closing to the opening auction, size = share of the last 15, 30, 60 and 120 minutes that fell (QQQ and SPY, decided 15:45), only on margin that is free that night. bp: more cost a side. mode always: every night the mean size."""
    global KS
    if KS is None:
        src=(NQ/"rebuild.py").read_text(encoding="utf-8"); g={"__name__":"rb","__file__":str(NQ/"rebuild.py")}; exec(compile(src,"rb","exec"),g); KS=g; g["R0"]=g["run"](1e5,day=False,Q=g["GQ"],S=g["GS"],ret=True)
    g=KS; Q,S,W=g["GQ"],g["GS"],g["R0"][1]; d=Q["d"]; sq,ss=g["PQ"][3],g["PS"][3]; n=np.array([W[y]["nQ"]*a+.8*W[y]["nS"]*b_ if y>=2020 else np.nan for y,a,b_ in zip(d.year,sq,ss)]); n=np.where(Q["half"]|~(n>=theta),0,n)
    if mode=="always": n=np.where(Q["half"]|(d.year<2020),0,np.nanmean(n[d.year>=2020]))
    on=np.r_[(Q["op"][1:]+.85*Q["div"][1:])/Q["off"][:-1]-1,0]; k=pd.Series(n,d.tz_localize(None).normalize() if d.tz is not None else d.normalize()).reindex(DI).fillna(0).values; ro=pd.Series(on,pd.DatetimeIndex(d).normalize()).reindex(DI).fillna(0).values
    use=NIGHT(small)+(0 if other is None else np.r_[(other["L"]*small+.3*other["h"])[1:],0]); cash=CASHF-(0 if other is None else np.r_[(other["L"]+other["h"]/2)[1:],0]); pos=np.minimum(k*size,np.maximum(0,1-use)/mg); L=r1(pos); r=r1(ro); bor=np.maximum(0,L-r1(np.maximum(cash,0)))
    fee=(.0132/680+.000025)*cost+bp*1e-4*2; ret=L*(r-TB)-L*fee-bor*spread*cost*nt/365; return dict(ret=ret,L=L,h=L*0,bor=bor,k=np.where(k*size>0,pos/np.maximum(k*size,1e-9),1.) ,day=np.zeros(T))
def more(x=.25,cost=1.,small=.5,dayfirst=0.,which="desk_new"):
    """control: x times more of the US Desk that is already held, on the same spare margin"""
    c=int(cost); r=US[f"{which}_{c}"].reindex(DI).fillna(0).values-TB; w=x*WD; lots,hed,ses=(r1(USE[k].values) for k in ("lots","hedge","session")); q=small*lots+.3*hed+.5*ses+.5*USE.report.values; m=w*q; room=np.maximum(0,1-r1(NIGHT(small))-dayfirst); k=np.where(m>0,np.minimum(1,room/np.maximum(m,1e-9)),1.); out=w*(lots+ses+hed/2)*k; bor=np.maximum(0,out-r1(CASHF))
    return dict(ret=k*w*r-bor*.015*cost*nt/365-np.abs(np.diff(np.r_[1,k]))*w*lots*.004*cost,L=w*(lots+ses)*k,h=w*hed*k,bor=bor,k=k,day=m*k)
DK=None
def native(lev,cost=1.,small=.5,which="desk",base=True):
    """the desk with larger lots (desk15.py) less the desk that is already in the plan; day: margin above what the plan counts for it"""
    global DK
    if DK is None: DK=dict(np.load(O/"data/desk15.npz"))
    k=f"{which}_{small}_{lev}_"; b=US["desk_new_%d"%int(cost)].reindex(DI).fillna(0).values if base else TB; q={n:DK[f"{n}_{k}1"] for n in ("lots","hedge","report","session")}; mg=lambda z:small*z["lots"]+.3*z["hedge"]+.5*z["report"]+.5*z["session"]; u={n:USE[n].values for n in q}
    return dict(ret=WD*(DK["r_"+k+str(int(cost))]-b),L=WD*r1(q["lots"]+q["session"]-(u["lots"]+u["session"] if base else 0)),h=WD*r1(q["hedge"]-(u["hedge"] if base else 0)),bor=np.maximum(0,-WD*r1(DK["cash_"+k+"1"]-q["hedge"]/2)),k=np.ones(T),day=WD*(mg(q)-(mg(u) if base else 0)))
def fr_px(s):
    d=pd.read_parquet(RS/f"round19/wildcard/data/us/{s}.parquet").adj; d.index=pd.DatetimeIndex(d.index).tz_localize(None).normalize(); return d.reindex(DI).ffill().pct_change().fillna(0).values
if __name__=="__main__":
    m=(yr>=2016)&(np.arange(T)<LAST_T); print("evening margin of the account, middle/most, small 50%:",np.round([np.median(NIGHT(.5)[m]),NIGHT(.5)[m].max()],2),"100%:",np.round([np.median(NIGHT(1.)[m]),NIGHT(1.)[m].max()],2),"free cash mean",CASHF[m].mean().round(2))
    rows=[]
    def go(n,q): s3(n,q["ret"],q=q); print("      cut on",round(100*(q["k"][m]<.999).mean(),1),"% of days, hedge",q["h"][m].mean().round(2),flush=True)
    for n in ("over5","over72"):
        for c in (1.,2.): go(f"{n} x{c}",make(n,cost=c))
        go(f"{n} small 100%",make(n,small=1.)); go(f"{n} never borrows",make(n,noborrow=True)); go(f"{n} desk's hedge filter",make(n,hf=HL)); go(f"{n} half hedge",make(n,hr=.5)); go(f"{n} no hedge",make(n,hr=0.)); go(f"{n} size 1.5",make(n,1.5)); go(f"{n} L cap .5",make(n,cap=.5))
    for n in ("keptS","keptI","keptH"):
        for c in (1.,2.): go(f"{n} x{c}",make(n,cost=c))
        go(f"{n} L cap .4",make(n,cap=.4)); go(f"{n} H21",make(n,Hs=(21,))); go(f"{n} H21 L cap .5",make(n,Hs=(21,),cap=.5))
    for c in (1.,2.): go(f"ovn .25 x{c}",series("ovn",.25,c)); go(f"repweek file x{c}",series("repweek",1.,c))
