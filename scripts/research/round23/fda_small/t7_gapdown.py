"""Gap down with an 8-K: dead names in, by item, year, cap, price, fee, spread; then books."""
from book import *
f_ = W / "e_gd.parquet"
if not f_.exists():
    K8 = pd.read_parquet(UT / "k8.parquet", columns=["j", "k", "items", "et"]); K8 = K8[DRUG[K8.j.values]]; g8 = K8.groupby(["j", "k"]).agg(items=("items", lambda x: ",".join(x.fillna(""))), et=("et", "max")).reset_index(); g8["sess"] = -1; e = study(g8, (1, 2, 3, 5, 10, 21, 42)); e = e[(e.op == 1)]; e.to_parquet(f_)
e = pd.read_parquet(f_); print("8-K mornings with an opening price", len(e)); hs = (1, 3, 5, 10, 21)
u = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9)]; d = u[(u.gap < -.14) & (u.gap > -3)].copy(); d = d.sort_values(["j", "k"]); d["since"] = d.k - d.groupby("j").k.shift(1); d = d[~(d.since <= 5)]; d["pa"] = d.p * np.exp(d.gap); d["mca"] = d.mc * np.exp(d.gap); d.to_parquet(W / "e_gd_use.parquet")
line(d, "all", hs); I = d["items"]; er = I.str.contains("2.02", regex=False); off = I.str.contains("3.02", regex=False) | (I.str.contains("1.01", regex=False) & ~er)
for nm, m in (("earnings 2.02", er), ("1.01 or 3.02 (deals, sales)", off & ~er), ("8.01/7.01 only", ~er & ~off & I.str.contains("8.01|7.01")), ("rest", ~er & ~off & ~I.str.contains("8.01|7.01")), ("SEC priced", SRC[d.j.values] == 0), ("ended", d.dead), ("price after <1", d.pa < 1), ("price after 1-3", d.pa.between(1, 3)), ("price after >3", d.pa > 3), ("cap after <50m", d.mca < 5e7), ("cap after 50-200m", d.mca.between(5e7, 2e8)), ("cap after >200m", d.mca > 2e8), ("fee<5%", d.fee < .05), ("fee 5-25%", d.fee.between(.05, .25)), ("fee>25%", d.fee > .25), ("big run before m21>30%", d.m21 > .26), ("m21<0", d.m21 < 0)): line(d[m], nm, hs)
print("x5 by year", (100 * d.groupby("y").x5.mean()).round(1).to_dict()); print("x21 by year", (100 * d.groupby("y").x21.mean()).round(1).to_dict(), d.groupby("y").size().to_dict()); print(d[["hs", "fee", "dv"]].describe().round(4).T.to_string())
