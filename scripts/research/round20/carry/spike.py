"""On days a small coin's perp ran away, how far above the spot did the perp's high print?"""
import eng as E, numpy as np, pandas as pd
r=[]
for L in ("spot","gs","bs"):
    for S in ("bn","by"):
        a,b=E.P(L,"h"),E.P(S,"h"); o=E.P(S,"o"); g=(E.P(S,"o")/E.P(L,"o")-1).abs()<.03
        cs=[c for c in a if c in b]; up=(b[cs]/o[cs]-1); q=(E.P(S,"q")[cs].rolling(30,min_periods=15).median().shift(1)>=5e6); gap=(b[cs]/a[cs]-1)
        for lo,hi in ((.3,.6),(.6,1),(1,2),(2,99)):
            m=(up>lo)&(up<=hi)&g[cs]&q; x=gap.where(m).stack(); r.append((L,S,f"+{lo:.0%}..",len(x),*(x.quantile([.05,.5,.75,.9,.97])*100).round(1)))
print(pd.DataFrame(r,columns="spot perp day n p5 p50 p75 p90 p97".split()).to_string())
