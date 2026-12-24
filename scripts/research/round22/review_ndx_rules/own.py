"""Notice Night on my own line (defeatbeta values, Yahoo bars). Only published exchange facts and signed deals as fixes; no depositary shares."""
from notice import *
CAME2={"CPB":"2024-08","NWL":"2018-12","PANW":"2021-10","WDAY":"2017-09","FISV":"2025-11","ASML":"2017-11","LYFT":"2019-03"}
DEAL={"NXPI":("2016-10","2018-07"),"HOLX":("2025-10","2099"),"SPLK":("2023-09","2099"),"SGEN":("2023-03","2099"),"XRAY":("2015-09","2016-02"),"EXAS":("2025-11","2099")}
LISTED={"TEAM":.47,"ZM":.6,"DDOG":.75,"ABNB":.5,"WDAY":.7,"APP":.8,"CRWV":.72,"Z":.8,"LYFT":.97,"ROKU":.88,"TTD":.9,"OKTA":.94,"CRWD":.85}
def mypicks(listed=False,adr=False,k=6):
    l=clean(); l=l[~((l.symbol=="LCID")&~l.me.between("2021-10","2023-12"))]
    l=l[[CAME2.get(s,"0")<=m and not (s in DEAL and DEAL[s][0]<=m<DEAL[s][1]) for s,m in zip(l.symbol,l.me)]]; l=l[~l.symbol.isin(["ZG","Z","MBLY","LBRDK","LBRDA","FWONK","FWONA"])]
    if not adr: l=l[~l.adr]
    if listed: l["mc"]=l.mc*np.where(l.me<"2026-05",l.symbol.map(LISTED).fillna(1),1)
    l=l.sort_values(["me","mc"],ascending=[True,False]); B={}; r=[]; ev=pd.read_csv(D/"changes.csv",parse_dates=["date"])
    for me,g in l.groupby("me"):
        m=pd.Period(me)+1; a=notice_day(m.year,m.month)
        if a+1>=len(CAL): continue
        M=set(ev["add"][(ev.date>g.d.max())&(ev.date<=CAL[a+1])].dropna())  # already in by then
        i=0
        for s in g.symbol:
            if s in M: continue
            B.setdefault(s,bars(s)); b=B[s]
            if b is None or CAL[a+1] not in b.index or CAL[a] not in b.index: continue
            i+=1; r.append((me,i,s,b.o[CAL[a+1]]/b.c[CAL[a]]-1,str(CAL[a+1].date())))
            if i==k: break
    return pd.DataFrame(r,columns="me rk t night next".split())
def ref(p,tag):
    q=p[(p.rk==1)&(p.next>="2015")&(p.next<"2026-05")&(p.next.str[5:7]!="12")]; x=q.night-QN.reindex(pd.to_datetime(q.next)).values; f=q.me.isin(FLAG["10bp"])
    for n,w in (("all",x>-9),("flagged",f.values),("not flagged",~f.values)): z=x[w]; print("   ",tag,n,f"{len(z)} nights {100*z.mean():+.2f}% t{z.mean()/z.std()*len(z)**.5:.1f} median {100*z.median():+.2f} before costs")
    return q.assign(x=x)
if __name__=="__main__":
    lp=labpicks(); a=ref(lp,"lab line"); n=ref(rerank(lp,["PDD","ARM","AZN"]),"lab line, no ADS"); y=n[n.next.str[:4]=="2020"]; print("2020 no ADS"," ".join(f"{r.next[5:]}:{r.t}{100*r.x:+.1f}" for r in y.itertuples()))
    for ls,ad in ((0,0),(1,0),(1,1)):
        p=mypicks(ls,ad); q=ref(p,f"MY line listed-class={ls} ads={ad}"); j=q.merge(a,on="me"); print("   same first pick as lab in",(j.t_x==j.t_y).mean().round(2))
        c,k,_=chain(p,decs(["PDD","ARM","AZN"]) if not ad else decs(),f"MY line listed={ls} ads={ad} (lab's flags, Dec)"); print("   by year",(100*c.groupby(c.index.str[:4]).sum()).round(1).to_dict())
        if ls and not ad: print(" ".join(f"{r.next[2:7]}:{r.t}{'!' if r.me in FLAG['10bp'] else ''}{100*r.x:+.1f}" for r in q.itertuples())); c.to_csv(D/"notice_own.csv")
