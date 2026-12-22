"""Original against exact mirror, before and after costs, by year; then as accounts of 20 slots."""
from common import *
x = pd.read_parquet(DATA / "yaml_trades.parquet")
mk = pd.read_parquet(DATA / "market.parquet")
cb = np.concatenate([[0], np.log1p(mk["btc"]).cumsum()])
ix = lambda t: ((t.astype("int64" ) if False else (t - mk.index[0]).dt.total_seconds() // 3600)).astype(int)
x["btc"] = np.expm1(cb[ix(x.t1).clip(upper=len(cb) - 1)] - cb[ix(x.t0)])
x["c"] = x["key"].map(lambda k: 2 * side_cost(k.split(":")[1])).astype(float)
x["yr"] = x.t0.dt.year; x["wk"] = (x.t0 - mk.index[0]).dt.days // 14
x["tier"] = np.where(x["rank"] <= 40, "1-40", np.where(x["rank"] <= 100, "41-100", "101-250"))
rows = []
for (ru, o, ti), g in x.groupby(["rule", "orig", "tier"]):
    sd = g.side.iloc[0] * (1 if o else -1)
    gross = sd * (g.ret.clip(upper=5) - g.fund)
    for nm, v in (("plain", gross - g.c), ("hedged", gross - sd * g.btc - g.c - .0014)):
        r = (v - v.mean()).groupby(g.wk).sum()
        by = v.groupby(g.yr).mean() * 100
        rows.append((ru, "orig" if o else "MIRROR", ti, nm, len(g), (gross if nm == "plain" else gross - sd * g.btc).mean() * 100, v.mean() * 100, v.mean() / (np.sqrt((r ** 2).sum()) / len(v)), (v > 0).mean() * 100, (by > 0).sum(), " ".join(f"{b:+.1f}" for b in by)))
t = pd.DataFrame(rows, columns="rule side tier hedge n gross% net% t win% up_years by_year".split()); t.to_csv(HERE / "yaml_mirror.csv", index=False)
pd.set_option("display.width", 220)
print("cells", len(t)); m = t[t.side == "MIRROR"]
print(m.sort_values("t", ascending=False).head(14).round(2).to_string(index=False))
print(t[t.side == "orig"].sort_values("t", ascending=False).head(12).round(2).to_string(index=False))
