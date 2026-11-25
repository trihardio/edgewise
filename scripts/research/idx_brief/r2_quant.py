# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
from edgewise.data.market import ROOT
cfg = yaml.safe_load((ROOT/"config"/"markets.yaml").read_text())["idx"]
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
o, h, l, c = p["open"], p["high"], p["low"], p["close"]
bands = cfg["tick_size_bands"]
def tk(df): return pd.DataFrame(signals.tick(df.to_numpy(), bands), index=df.index, columns=df.columns)
FEE_B, FEE_S = cfg["fees"]["buy_pct"]/100, cfg["fees"]["sell_pct"]/100
# net open->close of next day with 1 tick slippage each way + fees
o1, c1 = o.shift(-1), c.shift(-1)
ent = o1 + tk(o1); ext = c1 - tk(c1)
net_o2c = ext*(1-FEE_S)/(ent*(1+FEE_B)) - 1
def z(x):
    x = x.where(liq); return x.sub(x.mean(axis=1), axis=0).div(x.std(axis=1), axis=0)
def report(name, score, k=5, lab_gross=lab["o2c1"], lab_net=net_o2c, mask=None):
    s = score.where(liq)[ism]
    if mask is not None: s = s.where(mask[ism])
    rk = s.rank(axis=1, ascending=False)
    top = rk <= k
    g = lab_gross[ism].where(top).stack(); n = lab_net[ism].where(top).stack()
    g, n = g.dropna(), n.dropna()
    daily = lab_net[ism].where(top).mean(axis=1).dropna()
    yr = n.groupby(n.index.get_level_values(0).year).mean()*100
    print(f"{name:34s} n {len(n):5d} gross {g.mean()*100:+.2f}% net {n.mean()*100:+.2f}% win(net) {100*(n>0).mean():4.1f}% | daily mean {daily.mean()*100:+.2f}% t {daily.mean()/daily.std()*np.sqrt(len(daily)):+.1f} | " + " ".join(f"{y}:{v:+.2f}" for y,v in yr.items()))
x = lab["o2c1"].where(liq)[ism].stack().dropna(); print(f"base o2c1 liquid: mean {x.mean()*100:+.3f}% >0 {100*(x>0).mean():.1f}%  net mean {net_o2c.where(liq)[ism].stack().dropna().mean()*100:+.3f}%")
tc = (tk(c)/c).where(liq)[ism].stack().dropna(); print(f"one tick as % of price (liquid): median {tc.median()*100:.2f}%  p25 {tc.quantile(.25)*100:.2f}% p75 {tc.quantile(.75)*100:.2f}%")
print("\n-- intraday (buy next open, sell next close), top 5/day --")
report("reversal: -ret1", -f["ret1"])
report("-clv", -f["clv"])
report("flow20", f["flow20"])
comp = z(-f["ret1"]) + z(-f["clv"]) + z(f["flow20"]) + z(-f["atrp"])
report("composite rev+flow+lowvol", comp)
report("composite, top 3", comp, k=3)
report("composite, price>=1000", comp, mask=(c >= 1000))
report("washout: ret1<=-4% & flow20>0", -f["ret1"], mask=(f["ret1"] <= -0.04) & (f["flow20"] > 0))
report("momentum: ret1 (winners)", f["ret1"])
report("breakout hi20 & rvol>=2", f["hi20"], mask=(f["rvol"] >= 2) & (f["hi20"] > 0))
print("\n-- overnight (buy close, sell next open) for reference: needs a fill at the close --")
ent2 = c + tk(c); ext2 = o1 - tk(o1); net_gap = ext2*(1-FEE_S)/(ent2*(1+FEE_B)) - 1
report("winners ret1 top5", f["ret1"], lab_gross=lab["gap1"], lab_net=net_gap)
report("ret1>=10% & clv>=.9", f["ret1"], lab_gross=lab["gap1"], lab_net=net_gap, mask=(f["ret1"]>=0.10)&(f["clv"]>=0.9))
print("\n-- swing: buy next open, sell close of day N (no stop), top 3/day --")
for N in (3, 5, 10):
    cN = c.shift(-N); extN = cN - tk(cN); netN = extN*(1-FEE_S)/(ent*(1+FEE_B)) - 1
    grossN = cN/o1 - 1
    sw = z(f["hi20"]) + z(f["rvol"].clip(upper=5)) + z(-f["atrp"]) + z(f["flow20"])
    report(f"swing comp N={N}", sw, k=3, lab_gross=grossN, lab_net=netN)
    report(f"  breakout(hi20>0,rvol>=1.5) N={N}", f["flow20"], k=3, lab_gross=grossN, lab_net=netN, mask=(f["hi20"]>0)&(f["rvol"]>=1.5))
    report(f"  pullback(d50>0,ret5<0) N={N}", -f["ret5"], k=3, lab_gross=grossN, lab_net=netN, mask=(f["d50"]>0)&(f["ret5"]<0)&(f["flow20"]>0))
    x = grossN.where(liq)[ism].stack().dropna(); print(f"  base N={N}: mean {x.mean()*100:+.2f}% >0 {100*(x>0).mean():.1f}%")
