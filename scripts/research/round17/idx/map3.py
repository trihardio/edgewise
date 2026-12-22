"""Map part 3: do the best sorts still pay in weak markets, and does a rank composite clear 2x cost? h=20,60, liq and liq+mid."""
from lib import *
m=load(); f=feats(m); Cf=m["Cf"]; idx=Cf.index; q=idx.to_period("Q")
days=np.where(idx>="2005-01-01")[0][::5]
sets={"mom63":["mom63"],"hi52":["hi52"],"smooth":["smooth"],"volshock":["volshock"],"mom63+vs":["mom63","volshock"],"hi52+vs":["hi52","volshock"],
"smooth+vs":["smooth","volshock"],"smooth+hi52":["smooth","hi52"],"smooth+hi52+vs":["smooth","hi52","volshock"],"mom63+smooth+hi52+vs":["mom63","smooth","hi52","volshock"],"all4+resmom+dy":["mom63","smooth","hi52","volshock","resmom","dy"]}
U={"liq":m["liq"],"all1bn":m["liq"]|m["mid"]}
pd.set_option("display.width",200)
for h in (20,60):
    fw=(Cf.shift(-1-h)/Cf.shift(-1)-1)
    rows=[]
    for un,u in U.items():
        ranks={k:f[k].where(u).iloc[days].rank(axis=1,pct=True) for k in {x for v in sets.values() for x in v}}
        y=fw.where(u).iloc[days]; ex=y.sub(y.mean(axis=1),axis=0)
        for n,v in sets.items():
            s=sum(ranks[k].fillna(.4) for k in v).where(y.notna()&ranks["hi52"].notna())
            for top in ((10,) if un=="liq" else (10,20)):
                pick=s.rank(axis=1,ascending=False,method="first")<=top
                e=(ex.where(pick)).mean(axis=1).dropna(); a=(y.where(pick)).mean(axis=1).dropna(); o=odd(e.index)
                b=m["bull"].reindex(e.index)
                def t(x): g=x.groupby(x.index.to_period("Q")).mean(); return g.mean()/(g.std()/np.sqrt(len(g)))
                rows.append([un,n,top]+[round(z,2) for z in (100*e[o].mean(),t(e[o]),100*e[~o].mean(),t(e[~o]),100*a.mean(),100*y.mean(axis=1).mean(),100*e[b].mean(),100*e[~b].mean(),100*a[b].mean(),100*a[~b].mean(),100*np.nanmedian(y.where(pick)), 100*(y.where(pick).stack()>0.014).mean())])
    print("h",h); print(pd.DataFrame(rows,columns="univ set top ex_o t_o ex_e t_e abs uni ex_bull ex_not abs_bull abs_not med win".split()).to_string(index=False))
