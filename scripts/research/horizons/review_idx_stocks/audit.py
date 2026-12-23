import numpy as np, pandas as pd
from data import load, adjusted, ROOT
w = load(); x, c, last, p, first = adjusted(w); D = x.index; n = len(D)
print("days", n, "stocks", x.shape[1])
r = x.diff().where(c.notna() & last.notna())
rawr = np.log(c / last)
ca = (np.log(p / last).abs() > .005) & last.notna()
print("corporate-action days", int(ca.sum().sum()), "since 2021-11-23", int(ca.loc["2021-11-23":].sum().sum()), "small diffs", int(((np.log(p/last).abs()>1e-6)&~ca).sum().sum()))
j = ca.to_numpy().nonzero()
t = pd.DataFrame({"d": D[j[0]], "k": x.columns[j[1]], "last": last.to_numpy()[j], "ref": p.to_numpy()[j], "close": c.to_numpy()[j]})
t["vol"] = w["volume"].to_numpy()[j]; t["adjm"] = np.log(t.close/t.ref); t["rawm"] = np.log(t.close/t["last"])
bad = t[(t.adjm.abs() > t.rawm.abs()) & (t.adjm.abs() > .1)]
print("reference makes jump BIGGER:", len(bad)); print(bad.round(3).to_string(index=False)[:900])
up = t[t.ref > t["last"]*1.01]; print("reference above last close:", len(up)); print(up.round(3).head(12).to_string(index=False)[:900])
big = (r.abs() > np.log(1.36)) & (last >= 50); jj = big.to_numpy().nonzero()
b = pd.DataFrame({"d": D[jj[0]], "k": x.columns[jj[1]], "last": last.to_numpy()[jj], "ref": p.to_numpy()[jj], "close": c.to_numpy()[jj]})
b["age"] = [D.get_loc(d) - D.get_loc(first[k]) for d, k in zip(b.d, b.k)]
print("adjusted moves over 36% from Rp 50+:", len(b), "of them on listing days 0-2:", int((b.age <= 2).sum())); print(b[b.age > 2].to_string(index=False)[:900])
