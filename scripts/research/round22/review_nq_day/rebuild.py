"""Reviewer's own rebuild of nasdaq_day_book from the written rule only."""
import numpy as np, pandas as pd
from pathlib import Path
HERE=Path(__file__).resolve().parent
COST={"NQ":0.56,"ES":0.374}
SH=[0,1,2,3,4,5]; WD=[.5,.75,1.,1.25]

def pieces(m, cost=1.0, delay=0, vwap_every_bar=False, z1=-1.,z2=-1.5,look=14,bodymin=.25,late_night=False,minute=False,shares=('c1545','c1530','c15','c14')):
    """Per full session: arrays of net target position per 5-min bar for the band, plus returns of each piece."""
    g=np.load(HERE/f"data/{m}.npz",allow_pickle=True); f=g["full"]; idx=np.flatnonzero(f)
    O,H,L,C,V,P=[g[x][f] for x in "ohlcvp"]; days=pd.to_datetime(g["days"][f]); D=len(idx); k=COST[m]*cost
    jump=np.array([g["jump"][a+1:b+1].sum() if a>=0 else 0. for a,b in zip(np.r_[-1,idx[:-1]],idx)])  # contract change since the last full session
    pc=np.r_[np.nan,C[:-1,-1]]*np.exp(jump)                      # yesterday's 16:00 close in today's contract
    op=O[:,0]; mv=np.abs(C/op[:,None]-1)
    noise=np.full_like(mv,np.nan)
    cs=np.cumsum(np.vstack([np.zeros(78),mv]),0); noise[look:]=(cs[look:D]-cs[:D-look])/look
    ymove=np.r_[np.nan,(C[:-1,-1]/pc[:-1]-1)]                    # yesterday: 16:00 to 16:00
    z=ymove/noise[:,-1]
    vw=np.cumsum(P,1)/np.maximum(np.cumsum(V,1),1)
    up0=np.fmax(op,pc); lo0=np.fmin(op,pc)
    band=np.zeros((D,79))                                       # band[:,j] = position held during bar j
    for s in SH:
        for w in WD:
            p=np.zeros(D); held=np.zeros((D,79))
            chk=[6+s+6*i-1 for i in range(12)]                  # index of the bar that closes at the check time
            for j in range(78):
                if j in chk or (vwap_every_bar and j>5+s):
                    c=C[:,j]; p=np.where((p>0)&(c<vw[:,j]),0,p); p=np.where((p<0)&(c>vw[:,j]),0,p)
                if j in chk and 570+5*(j+1)<=930:
                    u=up0*(1+w*noise[:,j]); l=lo0*(1-w*noise[:,j])
                    p=np.where(c>u,1,np.where(c<l,-1,p)); p=np.where(np.isnan(u),0,p)
                held[:,j+1]=p
            held[:,78]=0; band+=held/24
    band=np.nan_to_num(band)
    size=np.where(z>z1,1.,np.where(z>z2,.5,0.)); size=np.where(np.isnan(z),0,size)
    fade=(z<z2)&(op<pc)
    px=np.hstack([O,C[:,-1:]])                                   # fill price at the start of bar j; last = 16:00 close
    if minute: px=np.hstack([g['o1'][f],C[:,-1:]])
    if delay: px=np.hstack([px[:,delay:78],np.repeat(px[:,-1:],delay+1,1)])
    def pnl(pos):                                                # pos held during bar j, filled at px[j]
        q=np.hstack([pos[:,:78],np.zeros((D,1))]); dq=np.diff(np.hstack([np.zeros((D,1)),q]),axis=1)
        return (q[:,:78]*np.diff(px,axis=1)).sum(1)/op-(np.abs(dq)*k).sum(1)/op
    out=pd.DataFrame(index=days); posn={}
    b=band*size[:,None]; out["band"]=pnl(b); posn["band"]=b
    fd=-band*fade[:,None]; out["fade"]=pnl(fd); posn["fade"]=fd
    out["band_all"]=pnl(band)
    # opening range
    body=C[:,0]-O[:,0]; rng=H[:,0]-L[:,0]; sd=np.sign(body)*(np.abs(body)>=bodymin*rng)*(rng>0)
    e=g['o1'][f][:,1] if minute else O[:,1]; stop=np.where(sd>0,L[:,0],H[:,0]); x=C[:,-1].copy(); done=sd==0; orp=np.zeros((D,79)); orp[:,1:78]=sd[:,None]
    for j in range(1,78):
        hit=~done&np.where(sd>0,L[:,j]<=stop,H[:,j]>=stop)
        fill=np.where(sd>0,np.minimum(stop,O[:,j]),np.maximum(stop,O[:,j])); x=np.where(hit,fill,x); orp[hit,j+1:]=0; done|=hit
    out["orb"]=np.where(sd!=0,(sd*(x-e)-2*k)/op,0.); posn["orb"]=orp
    # night: decided on closes to 16:00, held from the 16:00 open to the next full session's 09:30 open; booked on the exit day
    c16=g["c16"][f]; sh=np.mean([c16<g[c][f] for c in shares],0)
    o16=g["o1601" if late_night else "o16"][f]; o16=np.where(np.isnan(o16),g["o16"][f],o16); nxt_ok=np.r_[idx[1:]==idx[:-1]+1,False]
    r=np.zeros(D); ns=np.r_[0,(sh*nxt_ok)[:-1]]; ent=np.r_[np.nan,o16[:-1]]
    r=np.where(ns>0,ns*(op/np.exp(jump)/ent-1-2*k/ent),0.); out["night"]=r; posn["night"]=ns
    r1=np.where(np.r_[False,nxt_ok[:-1]],op/np.exp(jump)/ent-1,0.); out["night_all_gross"]=np.nan_to_num(r1)
    out["z"]=z; out["ns"]=ns
    return out,posn

def weights(X, years):
    """Each January from all earlier years: mean/variance, negatives 0; day pieces sum to 1, nights to 1, positive fades equal."""
    W={}
    for y in years:
        p=X[X.index.year<y]; s=(p.mean()/p.var()).clip(lower=0).fillna(0); w=pd.Series(0.,index=X.columns)
        for grp in (["band_NQ","band_ES","orb_NQ","orb_ES"],["night_NQ","night_ES"]):
            if s[grp].sum()>0: w[grp]=s[grp]/s[grp].sum()
        f=["fade_NQ","fade_ES"]; pos=[c for c in f if p[c].mean()>0]; w[pos]=1/len(pos) if pos else 0
        W[y]=w
    return pd.DataFrame(W).T

def stats(r,n=252):
    r=r.dropna(); e=(1+r).cumprod(); yrs=len(r)/n
    return dict(cagr=round((e.iloc[-1]**(1/yrs)-1)*100,1),sharpe=round(r.mean()/r.std()*n**.5,2),dd=round((e/np.maximum(e.cummax(),1)-1).min()*100,1),
                years={int(y):round(((1+g).prod()-1)*100,1) for y,g in r.groupby(r.index.year)})

def panel(**k):
    X={}
    for m in ("NQ","ES"):
        o,_=pieces(m,**k)
        for c in ("band","orb","night","fade","band_all"): X[f"{c}_{m}"]=o[c]
    return pd.DataFrame(X).fillna(0)

if __name__=="__main__":
    X=panel(); P=[c for c in X if "band_all" not in c]
    for c in X: a,b=X[c][X.index.year<2023],X[c][X.index.year>=2023]; print(c.ljust(12),"SR 17-22 %.2f  23-26 %.2f | bp/day %.1f %.1f"%(a.mean()/a.std()*252**.5,b.mean()/b.std()*252**.5,a.mean()*1e4,b.mean()*1e4))
    W=weights(X[P],range(2020,2027)); print(W.round(2).to_string())
    Y=X[X.index.year>=2020]; w=W.loc[Y.index.year].set_index(Y.index)
    book=(Y[P]*w).sum(axis=1); book.to_frame("ret").rename_axis("date").to_csv(HERE/"data/own_fractional.csv")
    day=(Y[[c for c in P if "night" not in c]]*w[[c for c in P if "night" not in c]]).sum(axis=1)
    print("BOOK",stats(book)); print("DAY",stats(day)); print("NIGHT",stats(book-day)); print("BOOK23",stats(book[book.index.year>=2023]))
    lab=pd.read_csv(HERE.parent/"nq_day/returns_nasdaq_day_book.csv",index_col=0,parse_dates=True).ret
    ld=pd.read_csv(HERE.parent/"nq_day/part_day.csv",index_col=0,parse_dates=True).ret; ln=pd.read_csv(HERE.parent/"nq_day/part_night.csv",index_col=0,parse_dates=True).ret
    print("LAB",stats(lab)); print("corr day",round(day.corr(ld),3),"night same date",round((book-day).corr(ln),3),"night lab shifted",round((book-day).corr(ln.shift(1)),3))
