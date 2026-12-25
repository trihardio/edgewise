"""Why the lab's day half makes more than mine: its choices put into my rebuild one at a time."""
from rebuild import *
RAW=H.parent/"nq_shares/data"
def at16(s):
    out={}
    for yr in range(2017,2027):
        p=next(q for q in (RAW/f"{s}_1m_{yr}.parquet",RAW/f"{s}_5m_{yr}.parquet") if q.exists()); d=pd.read_parquet(p,columns=["time","open"]); t=pd.to_datetime(d["time"],utc=True).dt.tz_convert("America/New_York")
        k=((t.dt.hour==16)&(t.dt.minute<5)).to_numpy(); out.update(d[k].groupby(t[k].dt.strftime("%Y-%m-%d")).open.first().to_dict())
    return out
import rebuild as rb
x16=pd.Series(at16("QQQ")); x16.index=pd.to_datetime(x16.index); x16=x16.reindex(GQ["d"]).to_numpy(); x16=np.where(np.isnan(x16),GQ["off"],x16)
np.save(H/"data/x16.npy",x16)
def day(exit_px=None,rnd=np.trunc,feq=False,theta=.25,eq=13500,mult=1.,Q=GQ,S=GS,pq=None,ps=None,spyk=.8,off=None,slip=.01,ret=False,flatfee=True,lab_theta=False):
    bq,fq,vq,*_=pq or PQ; bs,fs,vs,*_=ps or PS
    R,W,P=BASE; o=np.c_[Q["o"] if off is None else off,Q["off"] if exit_px is None else exit_px]; rows=[]; d=Q["d"]; turn=[]; pos_=[]
    for t in range(len(d)):
        if d[t].year<2020: continue
        if not vq[t]: rows.append(0.); turn.append(0); pos_.append(np.zeros(78)); continue
        w=dict(W[d[t].year]); 
        if feq: w["fQ"],w["fS"]=(.5,.5) if w["fQ"]>0 and w["fS"]>0 else (w["fQ"]>0,w["fS"]>0)
        want=w["bQ"]*bq[t]+w["fQ"]*fq[t]+spyk*(w["bS"]*bs[t]+w["fS"]*fs[t]); U=eq/680
        if lab_theta:   # the step is measured in rounded shares
            s=np.round(want*U); held=np.zeros(78); h=0
            for j in range(78):
                if s[j]!=h and (s[j]==0 or abs(s[j]-h)>=theta*U): h=s[j]
                held[j]=h
        else: held=rnd(step(want,theta)*U+(1e-9 if rnd is np.trunc else 0))
        x=np.diff(np.r_[0,held,0]); k=680/Q["op"][t]
        c=sum(fees(abs(v),680,d[t],v<0,slip,mult) for v in x[:-1] if v)+(fees(abs(x[-1]),680,d[t],x[-1]<0,.005 if exit_px is None else .01,mult) if x[-1] else 0)
        rows.append(((held*np.diff(o[t])).sum()*k-c)/eq); turn.append(abs(x).sum()/U); pos_.append(held/U)
    r=pd.Series(rows,d[d.year>=2020]); return (r,np.array(pos_),turn) if ret else r
BASE=run(13500,night=False,Q=GQ,S=GS,ret=True)
def show(n,r): print(f"{n:52s}",stat(r),"23-26",stat(r[r.index.year>2022]),"|",years(r))
if __name__=="__main__":
    show("mine",day()); show("+ whole shares rounded, not cut",day(rnd=np.round)); show("+ exit at first print after 16:00",day(rnd=np.round,exit_px=x16)); show("+ fades half and half",day(rnd=np.round,exit_px=x16,feq=True))
    show("+ step measured in rounded shares",day(lab_theta=True,exit_px=x16,feq=True)); show("same but official close",day(lab_theta=True,feq=True))
    # does the first print after 16:00 flatter?
    r,pos,_=day(rnd=np.round,ret=True); m=GQ["d"].year>=2020; e=(x16/GQ["off"]-1)[m]*1e4; l5=GQ["c"][m,-1]; L=(l5/GQ["off"][m]-1)*1e4
    p=pos[:,-1]; on=np.abs(p)>0; print("days held into close",on.sum(),"first print after 16:00 against the auction, in the position's favour, bp:",round(np.nanmean((np.sign(p)*e)[on]),2),"t",round(np.nanmean((np.sign(p)*e)[on])/np.nanstd((np.sign(p)*e)[on])*on.sum()**.5,1))
    for y in range(2020,2027):
        q=on&(GQ["d"][m].year==y); print(y,"16:00 print",round(np.mean((np.sign(p)*e)[q]),2),"last trade before 16:00",round(np.mean((np.sign(p)*L)[q]),2),"abs",round(np.mean(np.abs(e[q])),1))
    for dt in ("2025-04-09","2020-03-12","2022-05-02","2020-03-24"):
        t=GQ["d"].get_loc(dt); print(dt,"15:55 bar close",GQ["c"][t,-1],"official",round(GQ["off"][t],2),"first print 16:00",x16[t],"pos",pos[t-np.flatnonzero(m)[0]][-1].round(2))
