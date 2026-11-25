# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
from edgewise.data.market import ROOT
cfg = yaml.safe_load((ROOT/"config"/"markets.yaml").read_text())["idx"]
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
o, h, l, c, v = p["open"], p["high"], p["low"], p["close"], p["volume"]
bands = cfg["tick_size_bands"]
def tk(df): return pd.DataFrame(signals.tick(df.to_numpy(), bands), index=df.index, columns=df.columns)
FB, FS = cfg["fees"]["buy_pct"]/100, cfg["fees"]["sell_pct"]/100
o1, h1, l1, c1 = o.shift(-1), h.shift(-1), l.shift(-1), c.shift(-1)
def stat(name, ret, mask):
    x = ret.where(mask & liq)[ism].stack().dropna()
    if len(x) < 30: print(f"{name:52s} n {len(x)} (too few)"); return
    d = ret.where(mask & liq)[ism].mean(axis=1).dropna()
    yr = x.groupby(x.index.get_level_values(0).year).mean()*100
    print(f"{name:52s} n {len(x):6d} mean {x.mean()*100:+.2f}% med {x.median()*100:+.2f}% win {100*(x>0).mean():4.1f}% t(daily) {d.mean()/d.std()*np.sqrt(len(d)):+5.1f} | " + " ".join(f"{y}:{v:+.2f}" for y,v in yr.items()))
net = lambda ent, ext: ext*(1-FS)/(ent*(1+FB)) - 1
T = pd.DataFrame(True, index=c.index, columns=c.columns)
# universe splits
big = f["value20"] >= 50e9
print("== A. next-day open->close, NET with fees only (auction fills, no slippage) ==")
stat("all liquid", net(o1, c1), T)
stat("big (value20>=50B)", net(o1, c1), big)
# regime
jk = data.outside(); jk = jk[jk.symbol=="^JKSE"].set_index("date")["close"]; jk.index = pd.DatetimeIndex(jk.index)
jk = jk.reindex(c.index).ffill()
up = (jk > jk.rolling(20).mean()); reg = pd.DataFrame(np.repeat(up.to_numpy()[:,None], c.shape[1], 1), index=c.index, columns=c.columns)
stat("IHSG above MA20", net(o1, c1), reg); stat("IHSG below MA20", net(o1, c1), ~reg)
print("== B. gap-down reversal: enter just after the open (1 tick slip), exit close auction ==")
gap1 = o1/c - 1
for g in (-0.01, -0.02, -0.03, -0.05):
    stat(f"gap1<={g:.0%}", net(o1+tk(o1), c1), gap1 <= g)
    stat(f"gap1<={g:.0%} & flow20>0 & d50>0", net(o1+tk(o1), c1), (gap1 <= g)&(f["flow20"]>0)&(f["d50"]>0))
print("== C. dip-buy limit below prev close, exit at close auction (fill if low < limit) ==")
atr = f["atrp"]
for kx in (0.5, 1.0, 1.5):
    lim = c*(1 - kx*atr); lim = (lim/tk(lim)).apply(np.floor)*tk(lim)
    filled = (l1 < lim) & (o1 > lim)          # opens above the limit, trades down through it
    stat(f"limit c-{kx}ATR -> close", net(lim, c1), filled)
    stat(f"limit c-{kx}ATR -> close, flow20>0&d50>0", net(lim, c1), filled & (f["flow20"]>0)&(f["d50"]>0))
    stat(f"limit c-{kx}ATR -> next open (overnight)", net(lim, o.shift(-2)), filled)
print("== D. swing deciles by feature: buy next open, sell close N days later, NET fees only ==")
for N in (5, 10, 20):
    retN = net(o1, c.shift(-N))
    for fe in ("hi20", "atrp", "flow20", "ret20", "d50", "cost_gap", "rvol"):
        s = f[fe].where(liq)[ism]; q = s.rank(axis=1, pct=True)
        rows = []
        for a, b in ((0,.1),(.1,.3),(.3,.7),(.7,.9),(.9,1.01)):
            x = retN[ism].where((q>a)&(q<=b)).stack().dropna(); rows.append(f"{x.mean()*100:+.2f}")
        print(f"N={N:2d} {fe:9s} deciles[low..high]: " + "  ".join(rows))
    stat(f"N={N} all", retN, T); stat(f"N={N} IHSG>MA20", retN, reg); stat(f"N={N} big caps", retN, big)
    stat(f"N={N} big & IHSG>MA20 & d50>0 & flow20>0", retN, big & reg & (f["d50"]>0) & (f["flow20"]>0))
