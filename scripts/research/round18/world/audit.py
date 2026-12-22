import sys
import pandas as pd, numpy as np
import data as D, lib as L
d = L.Data(sys.argv[1])
u = sorted(set(sum(L.BLOCKS.values(), []) + D.SECT + D.CTRY))
rows = []
for s in u:
    q = d.cl[s].dropna()
    o, h, l, c = d.op[s].reindex(q.index), d.hi[s].reindex(q.index), d.lo[s].reindex(q.index), q
    r = d.r[s].reindex(q.index)
    v = r.rolling(60).std().shift(1)
    back = (r.abs() > 8 * v) & (r.shift(-1).abs() > 8 * v) & (np.sign(r) != np.sign(r.shift(-1)))
    rows.append(dict(s=s, first=q.index[0].date(), n=len(q), miss=int(d.cl[s][q.index[0]:].isna().sum()), flat=int((h == l).sum()), zopen=int(((o <= 0) | o.isna()).sum()),
                     o_eq_pc=int((o == c.shift()).sum()), zero_r=int((r == 0).sum()), gt15=int((r.abs() > .15).sum()), spikeback=int(back.sum()),
                     bad_range=int(((c > h * 1.0001) | (c < l * .9999) | (o > h * 1.0001) | (o < l * .9999)).sum())))
t = pd.DataFrame(rows).set_index("s"); t.to_csv(L.HERE / f"out/audit_{sys.argv[1]}.csv")
print(t.to_string()[:3600])
