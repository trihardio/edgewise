from eng import *
c = candidates(); c.to_parquet(H / "data/cand.parquet")
s = c[(c.age >= 3) & (c.age <= 45) & c.down & (c.clv5 < .5) & (c.qv14 > 3e5)].copy()
s["d"] = (2 * s.vol).clip(.05, .60)
h = hedge(); print(h.describe().round(4).to_string()); print(h.groupby(h.index.year)[["btc", "alt", "turn"]].sum().round(2).to_string())
mix = (.5 * h.btc + .5 * h.alt - .00105 * .5 * h.turn).to_numpy()
for re in (True, False):
    t = trades(s, reenter=re); y = t[t.day >= 731]
    print("reenter", re, "trades 22+", len(y), "meanR", round(y.R.mean(), 3), "win", round((y.R > 0).mean(), 2))
    for nm, hh in (("mix", mix), ("none", None), ("btc", h.btc.to_numpy())):
        r, g = book(t, hh); print(nm, stats(r["2022":]), "gross", round(g[731:].mean(), 2))
    if re: t.to_pickle(H / "data/t_fix.pkl")
