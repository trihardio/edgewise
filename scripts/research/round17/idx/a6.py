"""Route A, account rules: calendar-week look, stops, 1% risk sizing, industry cap, the 5% open-risk cap. Odd chooses, even checks."""
from book import *
m=load(); f=feats(m); P=prep(m); U=m["liq"]|m["mid"]; six=["mom63","smooth","hi52","volshock","resmom","dy"]; sc=zmix(f,six,U); g=m["bull"].to_numpy(); wk=weekly(P["idx"]); G=groups(m)
rows=[]
def go(n,s=sc,gt=g,**kw):
    kw={**dict(N=10,keep=25,look=wk),**kw}; e,T=run(P,s,gt,"2005-01-01","2020-01-01",**kw); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T); d=stats(e,None,e.index>="2015-01-01")
    log("A6:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"])); rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],c["days"],c["expo"],100*T.w.mean(),d["cagr"],d["dd"]]); return e,T
e,T=go("week look"); print("ATR20 % at entry",(100*T.atr).quantile([.1,.5,.9]).round(1).to_dict())
go("cap 3/industry",group=G); go("cap 2/industry",group=G,gmax=2)
go("stop5 close",stop=5); go("stop3",stop=3); go("trail4",trail=4); go("trail5",trail=5)
go("stop5 risk1%",stop=5,risk=.01); go("stop3 risk1%",stop=3,risk=.01); go("trail4 risk1%",trail=4,risk=.01)
go("stop3 risk1% N15",stop=3,risk=.01,N=15,keep=38); go("trail4 risk1% N15",trail=4,risk=.01,N=15,keep=38)
go("trail4 risk1% cap3",trail=4,risk=.01,group=G); go("trail4 cap3",trail=4,group=G); go("stop5 cap3",stop=5,group=G)
go("trail4 risk.5% open5%",trail=4,risk=.005,openrisk=.05); go("trail4 risk1% open5%",trail=4,risk=.01,openrisk=.05); go("trail4 cap3 2x cost",trail=4,group=G,k=2)
print(pd.DataFrame(rows,columns="name odd sh even sh all sh dd n_yr mean win be days expo w c15_19 dd15".split()).round(2).to_string(index=False))
