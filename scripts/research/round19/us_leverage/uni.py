"""Same engine on other fund lists: how much of the result is the hindsight choice of tech?"""
import lib,sig,stack,s5,ens
from lib import *
new={"RUT":("IWM","TNA",3,.032),"FIN":("XLF","FAS",3,.032),"ENE":("XLE","ERX",2,.022),"TEC":("XLK","TECL",3,.032),"EMK":("EEM","EDC",3,.040),"EAF":("EFA",None,3,.035),"DOW":("DIA",None,3,.030),"UTI":("XLU",None,3,.032),"STA":("XLP",None,3,.032),"HLT":("XLV",None,3,.032)}
import yfinance as yf
miss=[v[0] for v in new.values() if v[0] not in A]
f=HERE/"data/extra.parquet"
if not f.exists():
    x=yf.download(miss,start="1998-01-01",auto_adjust=False,progress=False,threads=1); x.index=pd.to_datetime(x.index).tz_localize(None); x[["Open","High","Low","Close","Adj Close"]].astype(float).to_parquet(f)
X=pd.read_parquet(f); Yb=pd.concat([Y,X],axis=1)
for m in(lib,sig,stack,s5,ens): m.Y=Yb; m.A=Yb["Adj Close"]
MAP=dict(stack.MAP); FUND=dict(stack.FUND); CAP={"GLD":2.,"ENE":2.}
def oc(t): return [Yb[k][t].reindex(P.index) for k in("Open","Close")]
for u,(t,e,L,d) in new.items():
    a=Yb["Adj Close"][t].reindex(P.index); P[u]=a.pct_change(fill_method=None); o,c=oc(t); i=(c/o-1).fillna(0); I[u]=(1+P[u].fillna(0)).cumprod()
    n=(1+P[u])/(1+i)-1; ov=f"{u}3"; s=(L*P[u]-(L-1)*P["cash"]-d/252); si=L*i; sn=(1+s)/(1+si)-1
    if e:
        x=Yb["Adj Close"][e].reindex(P.index); x=x.pct_change(fill_method=None); o,c=oc(e); j=c/o-1
        if u=="ENE": x=x.where(x.index>="2020-04-15"); j=j.where(j.index>="2020-04-15")   # ERX was 3x before
        ok=x.notna()&j.notna(); s=x.where(ok,s); sn=((1+x)/(1+j)-1).where(ok,sn); si=j.where(ok,si)
    lib.R[ov]=s; lib.ON[ov]=sn; lib.ID[ov]=si; MAP[u]=(t,); FUND[u]=ov
def engine(U,EQ,SUB,k=4,tv=.8,mix=(1,1),start="2004"):
    CAPM=pd.Series({u:CAP.get(u,3.) for u in U})
    for m in(stack,s5,ens): m.MAP=MAP; m.FUND=FUND; m.U=U; m.CAPM=CAPM; m.RU=P[U]; m.IU=I[U]
    ens.EQ=EQ; ens.SUB=SUB; d,p=ens.equal_risk(ens.fam_dm()).loc["2001":],ens.equal_risk(ens.fam_dip()).loc["2001":]
    o={}
    for n,E in(("dm+dip",(d*mix[0]+p*mix[1])/2),("dm",d),("dip",p)): o[n]=run_open(ens.cap_book(E,k,tv))[0]
    return o,(d,p)
def sub(U,EQ,lead): return [U,EQ+(["GLD"] if "GLD" in U else []),[lead]+[x for x in U if x in("LTB","GLD")]]
if __name__=="__main__":
    rows=[]; T={"original":(["NDX","SOX","SPX","LTB","GLD"],["NDX","SOX","SPX"],"NDX"),"no semis":(["NDX","SPX","LTB","GLD"],["NDX","SPX"],"NDX"),"no gold":(["NDX","SOX","SPX","LTB"],["NDX","SOX","SPX"],"NDX"),"no bonds":(["NDX","SOX","SPX","GLD"],["NDX","SOX","SPX"],"NDX"),
     "SPX only+LTB+GLD":(["SPX","LTB","GLD"],["SPX"],"SPX"),"SPX RUT DOW EAF":(["SPX","RUT","DOW","EAF","LTB","GLD"],["SPX","RUT","DOW","EAF"],"SPX"),
     "no-tech sectors":(["SPX","FIN","ENE","UTI","STA","HLT","LTB","GLD"],["SPX","FIN","ENE","UTI","STA","HLT"],"SPX"),
     "everything (12)":(["NDX","SOX","SPX","RUT","FIN","ENE","TEC","EMK","UTI","STA","HLT","EAF","LTB","GLD"],["NDX","SOX","SPX","RUT","FIN","ENE","TEC","EMK","UTI","STA","HLT","EAF"],"SPX")}
    for n,(u,e,l) in T.items():
        o,_=engine(u,e,sub(u,e,l))
        for k,r in o.items(): z=st(r,"2004"); rows.append(("uni",f"{n} {k}","2004",z)); print(n.ljust(18),k.ljust(7),list(z.values()),st(r,"2004","2012")["sh"],st(r,"2013","2018")["sh"],st(r,"2019")["sh"])
    log(rows)
