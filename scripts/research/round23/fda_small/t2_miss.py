"""Trial failures on disk: fees, spreads, price after the gap, by year, dead or alive, 8-K hour."""
from ev import *
e = pd.read_parquet(W / "e_trialmiss.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & ~(e.since <= 63)]; e["pa"] = e.p * np.exp(e.gap); e["mca"] = e.mc * np.exp(e.gap)
print(e[["fee", "hs", "pa", "mca", "dv", "sd"]].describe(percentiles=[.1, .25, .5, .75, .9]).round(4).to_string())
for nm, m in (("price after >= 1", e.pa >= 1), ("price after >= 2", e.pa >= 2), ("price after < 1", e.pa < 1), ("dead", e.dead), ("alive", ~e.dead), ("fee<.05", e.fee < .05), ("fee .05-.3", e.fee.between(.05, .3)), ("fee>.3", e.fee > .3), ("SEC priced", SRC[e.j.values] == 0), ("same-day hours", e.sess >= 0), ("runup m21>0", e.m21 > 0), ("runup m21<0", e.m21 <= 0)): line(e[m], nm, (1, 5, 21, 42, 63))
print((100 * e.groupby("y")[["gap", "x5", "x21", "x63"]].mean()).round(1).assign(n=e.groupby("y").size()).T.to_string())
print((100 * e.x21).describe(percentiles=[.05, .25, .5, .75, .95]).round(1).to_dict())
