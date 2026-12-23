"""Where the base book gains and loses: worst pair-days, wallet lows, who pays by year; and short leg choice among venues."""
import eng as E, pandas as pd, numpy as np
tb = E.tbill()
ps = E.simple(["bn","by","hl"])
A = E.pairs([("spot","bn")], ps)
g = pd.DataFrame(A["gain"], E.IDX, A["name"]); ok = pd.DataFrame(A["ok"], E.IDX, A["name"])
x = g.where(ok & (A["pred"]>3e-4)).stack(); x=x[x.index.get_level_values(0)>="2021"]
print("worst pair-days while a signal is on"); print((x.nsmallest(14)*100).round(1).to_string()); print("best"); print((x.nlargest(8)*100).round(1).to_string())
u = pd.DataFrame(A["up"], E.IDX, A["name"]).where(ok & (A["pred"]>3e-4)).stack(); u=u[u.index.get_level_values(0)>="2021"]
print("highest intraday high over open"); print((u.nlargest(12)*100).round(0).to_string())
