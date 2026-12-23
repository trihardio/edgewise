"""Base book: Binance spot long, Binance perp short; model against simple rule."""
import eng as E, itertools, pandas as pd, numpy as np
tb = E.tbill()
pm, co = E.fit_predict(["bn"], 30)
print((co*1).round(2).to_string())
ps = E.simple(["bn"])
for nm, p in (("model", pm), ("simple", ps)):
    A = E.pairs([("spot","bn")], p)
    print(nm, A["gain"].shape)
    for slots, hold, leave in itertools.product((10,20),(30,60),(0,.5,1)):
        x, dep, st, nt = E.run(A, tb, "2021-01-01", "2026-11-27", slots=slots, hold=hold, leave=leave)
        print(nm, slots, hold, leave, E.stats(x, tb), E.years(x), "dep", round(dep.mean(),2), "wallet", round(st.min(),2), nt, flush=True)
