"""Route A, first pass: a small planned grid (score x universe x N), everything else fixed: weekly look, keep = 2.5 N, bull gate."""
from book import *
m=load(); f=feats(m); P=prep(m); S,E="2005-01-01","2020-01-01"
Ug={"liq":m["liq"],"all1bn":m["liq"]|m["mid"]}
gates={"none":np.ones(len(P["idx"]),bool),"bull":m["bull"].to_numpy(),"br50":(m["br50"]>.5).to_numpy()}
sets={"mom63+vs":["mom63","volshock"],"smooth+hi52":["smooth","hi52"],"all4":["mom63","smooth","hi52","volshock"],"six":["mom63","smooth","hi52","volshock","resmom","dy"]}
rows=[]
def go(tag,sc,g,**kw):
    e,T=run(P,sc,gates[g],S,E,**kw); o=odd(e.index); a,b,c=stats(e,None,o),stats(e,None,~o),stats(e,T)
    log(tag,(a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"]),f"{g} {kw}"); rows.append([tag,g,kw.get("N"),a["cagr"],a["sh"],b["cagr"],b["sh"],c["cagr"],c["sh"],c["dd"],c["n_yr"],c["mean"],c["win"],c["be"],c["days"],c["expo"]])
for un,U in Ug.items():
    for n,v in sets.items():
        sc=zmix(f,v,U)
        for g in ("bull",):
            for N in (10,20): go(f"{un}:{n}",sc,g,N=N,keep=int(2.5*N))
for g in ("none","br50"): go("liq:all4",zmix(f,sets["all4"],Ug["liq"]),g,N=10,keep=25)
# the held tier: every liquid name, monthly look, names leave only when no longer liquid
allnames=np.where(m["liq"].to_numpy(),1.0,np.nan)
for g in ("none","bull","br50"): go("HOLD liquid tier",allnames,g,N=100,keep=10**5,every=20,cap=1e11,wmax=.01)
print(pd.DataFrame(rows,columns="name gate N odd sh even sh all sh dd n_yr mean win be days expo".split()).round(2).to_string(index=False))
