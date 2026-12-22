"""The gate, with the trailing stop in place: five versions, chosen on odd Sharpe with design drawdown inside the 25% limit."""
from rule import *
m=load(); f,P,U,sc,g,kw=setup(m); S,E="2005-01-01","2020-01-01"; al=np.ones(len(g),bool); br=m["br50"].to_numpy(); x2=m["x200"].to_numpy(); rows=[]
def go(n,gt,**k):
    e,T=run(P,sc,gt,S,E,**{**kw,**k}); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T); d=stats(e,None,e.index>="2015-01-01"); log("A8:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"]))
    y=e.groupby(e.index.year).last(); y=100*(y/y.shift(1).fillna(1e8)-1)
    rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],c["expo"],d["cagr"],d["sh"],d["dd"],y[2008],y[2013],y[2015],y[2018]])
go("bull, exit",g); go("x200, exit",x2); go("bull, entries only",g,gate_exit=False); go("half size outside bull",al,scale=np.where(g,1,.5)); go("half size below x200",al,scale=np.where(x2,1,.5)); go("half size br50<.5",al,scale=np.where(br>.5,1,.5)); go("no gate",al); go("no gate, risk .75%",al,risk=.0075)
print(pd.DataFrame(rows,columns="name odd sh even sh all sh dd n_yr mean win be expo c15 sh15 dd15 y08 y13 y15 y18".split()).round(2).to_string(index=False))
