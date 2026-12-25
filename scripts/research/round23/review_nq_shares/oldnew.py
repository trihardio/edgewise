"""Old form (micro contracts, two markets, opening range, votes at 16:00) and new form (QQQ shares) in one simulator, in steps. Futures bars from round 22's review grid."""
import sys; sys.dont_write_bytecode=True
from gap import *
Z=H.parents[1]/"round22/review_nq_day"; sys.path.append(str(Z))
import importlib.util; sp=importlib.util.spec_from_file_location("old22",Z/"rebuild.py"); O22=importlib.util.module_from_spec(sp); sp.loader.exec_module(O22)
def fut(m):
    z=np.load(Z/f"data/{m}.npz",allow_pickle=True); f=z["full"].astype(bool); d=pd.DatetimeIndex(pd.to_datetime(z["days"])); c=pd.DataFrame(z["c"]).ffill(axis=1).to_numpy(); o=np.where(np.isnan(z["o"]),c,z["o"]); o1=np.where(np.isnan(z["o1"]),o,z["o1"]); last=c[:,-1]
    vw=np.cumsum(np.nan_to_num(z["p"]),1)/np.maximum(np.cumsum(np.nan_to_num(z["v"]),1),1); j=z["jump"]; prev=np.r_[np.nan,last[:-1]]
    div=np.nan_to_num(-pd.Series(prev).ffill().to_numpy()*(np.exp(j)-1))      # a contract change treated as a dividend of the opposite sign
    return dict(d=d,c=c,o=o,o1=o1,vw=vw,div=div,off=last,op=o[:,0],yo=o[:,0],half=~f,o16=np.where(np.isnan(z["o16"]),last,z["o16"]),jump=j)
def book(X,cost,orb=None,theta=0.,one=False,votes="16",names=("Q","S"),days=None):
    P,pos,nv={}, {}, {}
    for n in names:
        S=X[n]; b,f,v,s45,s16,z=pieces(S); ok=np.where(v,1.,np.nan); P["b"+n],P["f"+n]=daypnl(b,S,cost[n])*ok,daypnl(f,S,cost[n])*ok; pos["b"+n],pos["f"+n]=b,f; s=s16 if votes=="16" else s45
        nxt=np.r_[0,np.where(S["half"],0,s)[:-1]]; ent=np.r_[np.nan,S["off"][:-1]]; w=(S["op"]+S["div"]*(.85 if orb is None else 1))/ent-1; P["n"+n]=np.nan_to_num(nxt*w-nxt*2*cost[n]/S["op"]); nv[n]=(nxt,np.nan_to_num(w))
        if orb is not None: P["o"+n]=orb[n].reindex(S["d"]).fillna(0).to_numpy()
    d=X["Q"]["d"]; g=[tuple(k for k in P if k[0] in "bo"),("fQ","fS"),("nQ","nS")]; W=weights(P,d,g); r=np.zeros(len(d)); dy=np.zeros(len(d))
    for t in range(len(d)):
        if d[t].year<2020: continue
        w=W[d[t].year]
        if one:
            S=X["Q"]; want=w["bQ"]*pos["bQ"][t]+w["fQ"]*pos["fQ"][t]+.8*(w["bS"]*pos["bS"][t]+w["fS"]*pos["fS"][t]); h=step(want,theta); f=np.r_[S["o"][t],S["off"][t]]
            dy[t]=((h*np.diff(f)).sum()-np.abs(np.diff(np.r_[0,h,0])).sum()*cost["Q"])/S["op"][t]; nw=w["nQ"]*nv["Q"][0][t]+.8*w["nS"]*nv["S"][0][t]; nw=nw*(nw>=theta); r[t]=dy[t]+nw*nv["Q"][1][t]-nw*2*cost["Q"]/S["op"][t]
        else: dy[t]=np.nansum([w[k]*P[k][t] for k in P if k[0]!="n"]); r[t]=dy[t]+sum(w[k]*P[k][t] for k in ("nQ","nS"))
    m=d.year>=2020; return pd.Series(r[m],d[m]),pd.Series(dy[m],d[m])
FQ,FS=fut("NQ"),fut("ES"); orb={}
for n,m in (("Q","NQ"),("S","ES")): orb[n]=O22.pieces(m)[0]["orb"]
new=run(100000,Q=GQ,S=GS).ret; new.index.name="date"
base,bd=book({"Q":FQ,"S":FS},{"Q":.56,"S":.374},orb); c=pd.DataFrame({"old":base})
tests={"A contracts, old rule":(base,bd),"A at double costs":book({"Q":FQ,"S":FS},{"Q":1.12,"S":.748},orb),"B contracts, no opening range":book({"Q":FQ,"S":FS},{"Q":.56,"S":.374}),
 "C shares, old rule, two funds, votes 16:00":book({"Q":GQ,"S":GS},{"Q":.01,"S":.01}),"D C with votes at 15:45":book({"Q":GQ,"S":GS},{"Q":.01,"S":.01},votes="45"),"E D all in QQQ x0.8":book({"Q":GQ,"S":GS},{"Q":.01,"S":.01},votes="45",one=True),
 "F E with the 25% step":book({"Q":GQ,"S":GS},{"Q":.01,"S":.01},votes="45",one=True,theta=.25)}
end=base.index[-1]; print("contracts end",end.date())
for n,(r,dd) in tests.items(): r=r[:end]; show(n,r); print("      day half",stat(dd[:end]),"corr with old",round(r.corr(base),2))
show("G whole shares and IBKR fees, $100k",new[:end]); x=(new[:end]-base).dropna(); print("G less A a year",round(x.mean()*25200,1),"t",round(x.mean()/x.std()*len(x)**.5,2),"by year",{int(y):round(v.sum()*100,1) for y,v in x.groupby(x.index.year)})
for f in ("returns_nasdaq_day_book","returns_nasdaq_day_book_1min_late"): show("round 22 reviewer "+f[-9:],pd.read_csv(Z/f"{f}.csv",index_col=0,parse_dates=True).ret)
