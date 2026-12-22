"""Route B and the score's parts: drop one, add low volatility; plus the clean-open years 2015-2019 alone and the high tier."""
from book import *
m=load(); f=feats(m); P=prep(m); U=m["liq"]|m["mid"]; six=["mom63","smooth","hi52","volshock","resmom","dy"]; g=m["bull"].to_numpy()
f["lowvol"]=-f["vol250"]; f["lowmax"]=-f["max21"]
flat=((m["H"]==m["L"])|m["C"].isna()).rolling(20).mean(); val=f["val20"]
U2=m["C"].notna()&(flat<=.2)&(val>=1e9)&(m["C"].notna().cumsum()>=60)      # no price floor (that one sees later splits), a flat-bar filter instead
U3=U&(val>=2.5e9); U4=U&(val>=1e10)
rows=[]
def go(n,s,**kw):
    e,T=run(P,s,g,"2005-01-01","2020-01-01",**{**dict(N=10,keep=25),**kw}); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T); d=stats(e,None,e.index>="2015-01-01")
    log("A5:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"])); rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],d["cagr"],d["sh"],d["dd"]])
go("base",zmix(f,six,U))
for x in six: go("drop "+x,zmix(f,[k for k in six if k!=x],U))
go("+lowvol",zmix(f,six+["lowvol"],U)); go("+2 lowvol",zmix(f,six+["lowvol"]*2,U)); go("+lowmax",zmix(f,six+["lowmax"],U)); go("smooth only",zmix(f,["smooth"],U)); go("+cloc20",zmix(f,six+["cloc20"],U))
go("flat filter, no price floor",zmix(f,six,U2)); go("floor 2.5bn",zmix(f,six,U3)); go("floor 10bn",zmix(f,six,U4))
print(pd.DataFrame(rows,columns="name odd sh even sh all sh dd n_yr mean win be c15_19 sh dd".split()).round(2).to_string(index=False))
