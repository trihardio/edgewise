"""Notice Night rebuilt: the lab's picks re-ranked under consistent rules, and my own line with Yahoo prices. Same 18 versions, same January choice (best t so far)."""
import numpy as np, pandas as pd, sys
from line import *
from picks import clean
L=RS/"round22/ndx_rules/data"; C=.0012
def bars(t):
    f=D/"px"/f"{t}.parquet"
    if not f.exists(): return None
    d=pd.read_parquet(f); a=d.adj_close/d.close; return pd.DataFrame({"o":d.open*a,"c":d.adj_close})
Q=bars("QQQ"); CAL=Q.index[(Q.index>="2011-12-01")&(Q.index<"2026-12-24")]; Q=Q.reindex(CAL); QN=(Q.o/Q.c.shift()-1)
def notice_day(y,m):
    """close to buy at: sixth session before the Monday (or next open day) after the third Friday"""
    d=pd.date_range(f"{y}-{m:02d}-01",periods=31); f=d[d.day_of_week==4][2]; return CAL.searchsorted(f+pd.Timedelta(days=1))-6
low=pd.read_parquet(L/"low.parquet"); low=low[~low.t.isin("WBD CRWD ORLY NWSA SMCI CERN LLTC SPLS FTNT".split())]
FLAG={"every":None,"10bp":set(low.d.str[:7]),"9bp":set(low.d[low.w2<9].str[:7])}
ann=pd.read_parquet(L/"ann_names.parquet")
def chain(p,dec,tag,show=True,y0=2015):
    """p: me (month-end), rk, t, night (raw close-to-open), next (first session after). dec: y,t,raw,qqq"""
    V={}
    for tr in FLAG:
        x=p[(p.next<"2026-05-01")&(p.next.str[5:7]!="12")]; x=x if FLAG[tr] is None else x[x.me.isin(FLAG[tr])]
        for k in (1,2,3):
            a=x[x.rk<=k].groupby("next").night.mean()
            j=p[(p.me=="2026-05")&(p.rk<=4)].groupby("next").night.mean()
            for de in (0,1):
                b=[a,j]
                if de: g=dec.groupby("next").raw.mean(); b.append(g)
                r=pd.concat(b).sort_index(); r=r-QN.reindex(pd.to_datetime(r.index)).values-C; V[tr,k,de]=r.dropna()
    o=[]; pick={}
    for y in range(y0,2027):
        def t(v): q=V[v][V[v].index<f"{y}"]; return q.mean()/q.std()*len(q)**.5 if len(q)>5 else -9
        b=max(V,key=t); pick[y]=b; o.append(V[b][(V[b].index>=f"{y}")&(V[b].index<f"{y+1}")])
    c=pd.concat(o); n=12; q=c.values
    if show: print(f"{tag:44s} nights {len(c)} mean {100*c.mean():+.2f}% t {c.mean()/c.std()*len(c)**.5:.1f} green {100*(c>0).mean():.0f}% worst {100*c.min():.1f} a year {100*((1+c).prod()**(1/n)-1):+.2f}% | no best 3 {100*((1+c.sort_values()[:-3]).prod()**(1/n)-1):+.2f}% | 2x cost {100*((1+c-C).prod()**(1/n)-1):+.2f}% | every/1/Dec {100*V['every',1,1]['2015':].mean():+.2f} t {V['every',1,1]['2015':].mean()/V['every',1,1]['2015':].std()*len(V['every',1,1]['2015':])**.5:.1f}")
    return c,pick,V
def labpicks():
    f=pd.read_parquet(L/"ev1.parquet"); f["me"]=f.d.str[:7]; N=np.load(L/"line_legs.npz")["N"].astype(float); r=[]
    for i,x in f.iterrows():
        m=pd.Period(x.me)+1; a=notice_day(m.year,m.month)
        if a+1<len(CAL): r.append((x.me,int(x["rank"]),x.t,N[i][x.h],str(CAL[a+1].date()),x.s,x.h))
    return pd.DataFrame(r,columns="me rk t night next s h".split())
def rerank(p,out): q=p[~p.t.isin(out)].copy(); q["rk"]=q.groupby("me").cumcount()+1; return q
def decs(out=()):
    a=ann[~ann.t.isin(out)&ann.raw.notna()].copy(); nx=[]
    for y in a.y: nx.append(str(CAL[notice_day(y,12)+1].date()))
    a["next"]=nx; return a
if __name__=="__main__":
    p=labpicks(); print("FLAG months",len(FLAG["10bp"]),len(FLAG["9bp"]))
    c0,k,V=chain(p,decs(),"lab's picks, my chain"); print(k)
    ADS=["PDD","ARM","AZN"]; c1,k1,_=chain(rerank(p,ADS),decs(ADS),"no depositary share at all"); print(k1); print("by year",(100*c1.groupby(c1.index.str[:4]).sum()).round(1).to_dict())
    for z in ADS: chain(rerank(p,[z]),decs([z]),f"without {z}")
    c1.to_csv(D/"notice_noads.csv")
    for v in V: r=V[v]["2012":]; print(v,len(r),f"{100*r.mean():+.2f} t{r.mean()/r.std()*len(r)**.5:.1f}",end=" | ")
