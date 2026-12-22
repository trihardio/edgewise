"""One change at a time around the 1bn 'six' book (N=10, keep=25, weekly, bull gate). Odd chooses, even checks."""
from book import *
m=load(); f=feats(m); P=prep(m); U=m["liq"]|m["mid"]; six=["mom63","smooth","hi52","volshock","resmom","dy"]; sc=zmix(f,six,U); g=m["bull"].to_numpy(); v60=f["vol60"].to_numpy(float)
br=m["br50"].to_numpy(); x200=m["x200"].to_numpy(); al=np.ones(len(g),bool); base=dict(N=10,keep=25); adv=f["val20"].to_numpy(float)
rows=[]
def go(n,s=sc,gt=g,**kw):
    kw={**base,**kw}; e,T=run(P,s,gt,"2005-01-01","2020-01-01",**kw); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T)
    log("A:"+n,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"])); rows.append([n,a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["med"],c["win"],c["be"],c["days"],c["expo"]])
go("base"); 
for i in (1,2,3,4): go(f"offset{i}",offset=i)
go("monthly",every=20); go("every 10",every=10); go("daily",every=1)
go("keep15",keep=15); go("keep40",keep=40); go("N7",N=7,keep=18); go("N15",N=15,keep=38)
go("gate x200",gt=x200); go("gate bull|br>.5",gt=g|(br>.5)); go("gate bull&br>.4",gt=g&(br>.4)); go("gate entries only",gate_exit=False); go("no gate",gt=al)
go("stop3atr",stop=3); go("stop5atr",stop=5); go("trail4atr",trail=4); go("trail6atr",trail=6); go("trail8atr",trail=8)
go("inv vol",vol=v60); go("2x cost",k=2); go("fill at close",at_close=True); go("adv5%",adv=adv)
print(pd.DataFrame(rows,columns="name odd sh even sh all sh dd n_yr mean med win be days expo".split()).round(2).to_string(index=False))
