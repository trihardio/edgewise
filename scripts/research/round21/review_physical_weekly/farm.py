from core import *
import sys
BK={"fert3":"CF MOS NTR".split(),"fert8":"CF MOS NTR IPI ICL UAN LXU SQM".split(),"mach":"DE AGCO CNH TITN LNN".split(),"chem":"FMC SMG AVD CTVA".split()}
def prices():
    p=pd.read_parquet(D/"yf.parquet"); p.index=p.index.astype("datetime64[ns]"); a=p.filter(like="Adj Close|"); a.columns=[c.split("|")[1] for c in a]
    a=a[a["SPY"].notna()]; r=a.pct_change(fill_method=None); rf=a["^IRX"].ffill().shift(1)/100/252; return a,r,rf
def farm_versions(days,lag=12):
    I,C,N=insp(); ex,net,out=esr(); V={}; si=I.rolling(260,min_periods=100).mean(); se=ex.rolling(260,min_periods=52).mean(); ri=I.index+pd.Timedelta(days=lag); rs=rel_sales(ex.index)
    def comb(z,rel):                                                     # mean of the crop signals, rescaled by its own trailing 750-day mean size
        m=z.mean(axis=1); return (m/m.abs().rolling(750,min_periods=250).mean()).clip(-2,2)
    d=lambda x,rel: daily(x,rel,days)
    base={n:d(dev(I,n,si),ri) for n in (4,13,26,52)}
    for n in base: V[f"insp{n}"]=comb(base[n],0)
    V["inspB"]=comb(sum(base.values())/4,0); V["inspCN26"]=comb(d(dev(C,26,si),ri),0); V["inspXC26"]=comb(d(dev(N,26,si),ri),0)
    for c in ("corn","soy","srw","hrw"): V[f"insp26_{c}"]=comb(base[26][[c]],0)
    S={f"net{n}":d(dev(net,n,se),rs) for n in (13,26)}; S.update({f"ship{n}":d(dev(ex,n,se),rs) for n in (13,26,52)}); S["out"]=d(dev(out,1,se,True),rs)
    for k in S: V[k]=comb(S[k],0)
    V["salesB"]=comb(sum(S.values())/6,0); return V
class Farm:
    def __init__(s,baskets=BK,a=None,r=None,rf=None,cost=.0008,borrow=.01):
        s.a,s.r,s.rf=(a,r,rf) if a is not None else prices(); s.r=s.r["1994":]; s.rf=s.rf["1994":].fillna(0); s.days=s.r.index; s.cost,s.borrow=cost,borrow; s.b={}
        spy=s.r["SPY"]
        for k,n in baskets.items():
            x=s.r[[c for c in n if c in s.r]]; live=x.notna(); c=live.sum(axis=1); rb=x.mean(axis=1).where(c>=1)
            beta=(rb.rolling(250,min_periods=125).cov(spy)/spy.rolling(250,min_periods=125).var()).shift(1).clip(0,2.5); s.b[k]=(rb,beta)
        s.keys=list(s.b); s.R=pd.DataFrame({k:v[0] for k,v in s.b.items()}); s.BE=pd.DataFrame({k:v[1] for k,v in s.b.items()}); s.spy=spy
        s.net=s.R.sub(s.rf,axis=0)-s.BE.shift(1).mul(spy-s.rf,axis=0)     # excess of a hedged long basket, hedge ratio known the day before
        s.vol=s.net.ewm(span=60,min_periods=60).std()*ANN
    def weight(s,v,k,risk=.10):
        w=pd.DataFrame(0.,s.days,s.keys); w[k]=(v.reindex(s.days)*risk/s.vol[k]).where(s.vol[k].notna()&s.BE[k].notna()).fillna(0); return w
    def gross(s,w): return (w.abs()*(1+s.BE.fillna(0))).sum(axis=1)      # hedge counted basket by basket
    def pnl(s,w,kk=1.,lag=2,parts=False):
        h=w.shift(lag).fillna(0); be=s.BE.shift(lag); spyw=-(h*be.fillna(0)).sum(axis=1)
        g=h*s.R.sub(s.rf,axis=0).fillna(0); gp=g.sum(axis=1)+spyw*(s.spy-s.rf).fillna(0)
        tr=h.diff().abs().sum(axis=1)+spyw.diff().abs(); short=h.clip(upper=0).abs().sum(axis=1)+spyw.clip(upper=0).abs()
        return gp-kk*(tr.fillna(0)*s.cost+short*s.borrow/252)
if __name__=="__main__":
    F=Farm(); V=farm_versions(F.days); print({k:str(v.first_valid_index())[:10] for k,v in V.items()}); print(F.R.notna().idxmax().astype(str).to_dict())
    W={f"{b}~{k}":F.weight(v,b) for b in BK for k,v in V.items()}
    P1=pd.DataFrame({k:F.pnl(w) for k,w in W.items()}); P2=pd.DataFrame({k:F.pnl(w,2) for k,w in W.items()}); pass
    s=lambda y:(y.mean()/y.std()*ANN); nz=lambda y:y[y.ne(0).idxmax():]
    print("net Sharpe by basket/signal"); print(pd.DataFrame({b:{k:s(nz(P1[f"{b}~{k}"])) for k in V} for b in BK}).round(2).to_string())

    w,pick=rolling(W,P2,2000); full=lever(w,F.pnl,gross=F.gross); y=F.pnl(full)["2000":]; y2=F.pnl(full,2)["2000":]
    a,yr=st(y,"rolling"); print(a); print((100*yr).round(0).astype(int).to_dict()); print(st(y2,"2x")[0])
    allw=lever(sum(W.values())/len(W),F.pnl,gross=F.gross); print(st(F.pnl(allw)["2000":],"all, no choice")[0])
    print("long only",st(F.pnl(full.clip(lower=0))["2000":])[0]); print("short only",st(F.pnl(full.clip(upper=0))["2000":])[0])
    con=lever(sum(F.weight(pd.Series(1.,F.days),b) for b in BK),F.pnl,gross=F.gross); print("always long, hedged",st(F.pnl(con)["2000":])[0])
    lab=pd.read_csv(H.parent/"physical_weekly/returns_farm_suppliers.csv",parse_dates=["date"]).set_index("date").ret
    j=pd.concat([y,lab],axis=1).dropna(); print("lab file",st(lab)[0],"corr",round(j.corr().iloc[0,1],3)); y.to_frame("ret").to_csv(H/"data/mine_farm.csv")
    bta=np.polyfit(F.spy.reindex(y.index).fillna(0),y,1)[0]; print("beta to SPY",round(bta,3))
