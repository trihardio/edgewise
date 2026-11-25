# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
from edgewise.data.market import ROOT
cfg = yaml.safe_load((ROOT/"config"/"markets.yaml").read_text())["idx"]
FB, FS = cfg["fees"]["buy_pct"]/100, cfg["fees"]["sell_pct"]/100
p, f, lab = load()
idx = f["liquid"].index; ism = (idx >= "2022-09-01") & (idx <= IS_END)     # 120-day lookbacks need a longer warm-up
o, h, l, c, v = (p[k] for k in ("open","high","low","close","volume"))
shares = pd.Series({u["ticker"]: u["market_cap"] for u in data.universe()}) / c.ffill().iloc[-1]
cap = (c*shares).where(f["value20"] >= 2e9)
o1 = o.shift(-1)
out = data.outside(); jk = out[out.symbol=="^JKSE"].set_index("date")["close"]; jk.index = pd.DatetimeIndex(jk.index); jk = jk[~jk.index.duplicated()].reindex(idx).ffill()
def stat(name, ret, mask, bench=None):
    x = ret.where(mask)[ism].stack().dropna()
    if len(x) < 30: print(f"{name:46s} n {len(x)}"); return
    d = ret.where(mask)[ism].mean(axis=1).dropna(); yr = x.groupby(x.index.get_level_values(0).year).mean()*100
    extra = "" if bench is None else f" | vs IHSG same window {((d - bench.reindex(d.index)).mean())*100:+.2f}%"
    print(f"{name:46s} n {len(x):6d} mean {x.mean()*100:+.2f}% med {x.median()*100:+.2f}% win {100*(x>0).mean():4.1f}% t(daily, overlapping) {d.mean()/d.std()*np.sqrt(len(d)):+5.1f} | " + " ".join(f"{y}:{v:+.2f}" for y, v in yr.items()) + extra)
for U in (50, 100):
    top = cap.rank(axis=1, ascending=False) <= U
    for N in (20, 40):
        r = (c.shift(-N)*(1-FS))/(o1*(1+FB)) - 1
        jb = jk.shift(-N)/jk - 1
        print(f"-- top {U} by cap, hold {N} sessions (net of fees) --")
        stat("base", r, top, jb)
        mom60 = c.shift(5)/c.shift(65) - 1; mom120 = c.shift(5)/c.shift(125) - 1
        for nm, sig in (("mom60 (skip 5d)", mom60), ("mom120 (skip 5d)", mom120), ("low vol (atrp low)", -f["atrp"]), ("cost_gap high", f["cost_gap"]), ("flow20 high", f["flow20"])):
            q = sig.where(top).rank(axis=1, pct=True)
            stat(f"{nm}: top quintile", r, top & (q > 0.8), jb); stat(f"{nm}: bottom quintile", r, top & (q <= 0.2), jb)
        ma100 = c.rolling(100, min_periods=80).mean()
        stat("trend: c>MA100 & MA20>MA50", r, top & (c > ma100) & (f["d20"] < f["d50"]), jb)
        stat("deep pullback: ret20<=-15%", r, top & (f["ret20"] <= -0.15), jb)
        stat("deep pullback & c>MA100", r, top & (f["ret20"] <= -0.10) & (c > ma100), jb)
