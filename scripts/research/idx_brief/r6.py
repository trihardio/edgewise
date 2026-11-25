# ruff: noqa  (exploratory research script, kept as the record of what was tested; see RESEARCH_LOG.md)
import sys, yaml; sys.path.insert(0, sys.argv[1])
from research_common import *
from edgewise.data.market import ROOT
cfg = yaml.safe_load((ROOT/"config"/"markets.yaml").read_text())["idx"]; bands = cfg["tick_size_bands"]
FB, FS = cfg["fees"]["buy_pct"]/100, cfg["fees"]["sell_pct"]/100
p, f, lab = load()
liq = f["liquid"]; idx = liq.index; ism = is_mask(idx)
o, h, l, c, v = (p[k] for k in ("open","high","low","close","volume"))
print("== E2 hour-by-hour profile, liquid stocks, hourly bars (IS part: 2023-11 .. 2025-05) ==")
hh = pd.read_parquet(sys.argv[1] + "/idx_hourly.parquet")
hh["time"] = pd.to_datetime(hh["time"]).dt.tz_convert("Asia/Jakarta"); hh["date"] = pd.DatetimeIndex(hh["time"].dt.date); hh["hr"] = hh["time"].dt.hour
hh = hh[(hh.date >= "2023-11-01") & (hh.date <= IS_END)]
lq = f["liquid"].shift(1).stack(); lq = lq[lq.fillna(False).astype(bool)].index      # liquid as of the day before
hh = hh.set_index(["date", "symbol"]); hh = hh[hh.index.isin(lq)].reset_index()
print("bars/day hours:", sorted(hh.hr.unique()), "| rows", len(hh), "| days", hh.date.nunique(), "| symbols", hh.symbol.nunique())
pc = c.shift(1).stack().rename("pc"); hh = hh.join(pc, on=["date", "symbol"])
g = hh.pivot_table(index=["date", "symbol"], columns="hr", values=["open", "close", "low", "high"])
first_open = g["open"].bfill(axis=1).iloc[:, 0]
print("avg cumulative return from the day's open to each bar's close (%):")
print("   " + "  ".join(f"{hr:02d}h {((g['close'][hr]/first_open - 1).mean()*100):+.3f}" for hr in g["close"].columns))
print("avg return from each bar's close to the day's last close (%):")
last_close = g["close"].ffill(axis=1).iloc[:, -1]
print("   " + "  ".join(f"{hr:02d}h {((last_close/g['close'][hr] - 1).mean()*100):+.3f}" for hr in g["close"].columns))
lows = g["low"]; print("share of days whose low falls in each bar: " + "  ".join(f"{hr:02d}h {100*(lows.idxmin(axis=1)==hr).mean():.0f}%" for hr in lows.columns))
highs = g["high"]; print("share of days whose high falls in each bar: " + "  ".join(f"{hr:02d}h {100*(highs.idxmax(axis=1)==hr).mean():.0f}%" for hr in highs.columns))
print("\n== E5 overnight: buy the close auction, sell the next open auction (fees only, no slippage), IS, daily bars ==")
o1 = o.shift(-1); gapn = (o1*(1-FS))/(c*(1+FB)) - 1
r1, clv, rvol = f["ret1"], f["clv"], f["rvol"]
ara = pd.DataFrame(signals.ara_pct(c.shift(1).to_numpy(), cfg), index=c.index, columns=c.columns)/100
at_ara = (r1 >= ara - 0.012)                    # closed at or within about a tick of the upper limit: no sellers
def stat(name, ret, mask):
    x = ret.where(mask & liq)[ism].stack().dropna()
    if len(x) < 30: print(f"{name:46s} n {len(x)}"); return
    d = ret.where(mask & liq)[ism].mean(axis=1).dropna(); yr = x.groupby(x.index.get_level_values(0).year).mean()*100
    print(f"{name:46s} n {len(x):5d} mean {x.mean()*100:+.2f}% med {x.median()*100:+.2f}% win {100*(x>0).mean():4.1f}% worst {x.min()*100:+.0f}% t {d.mean()/d.std()*np.sqrt(len(d)):+5.1f} | " + " ".join(f"{y}:{v:+.2f}" for y, v in yr.items()))
T = pd.DataFrame(True, index=c.index, columns=c.columns)
stat("all liquid", gapn, T)
stat("ret1>=3%", gapn, r1 >= .03); stat("ret1>=5%", gapn, r1 >= .05); stat("ret1>=8%", gapn, r1 >= .08)
stat("ret1>=5%, not at ARA", gapn, (r1 >= .05) & ~at_ara)
stat("ret1>=5%, clv>=.8, not at ARA", gapn, (r1 >= .05) & (clv >= .8) & ~at_ara)
stat("ret1>=5%, clv>=.8, rvol>=2, not at ARA", gapn, (r1 >= .05) & (clv >= .8) & (rvol >= 2) & ~at_ara)
stat("ret1>=8%, clv>=.8, not at ARA", gapn, (r1 >= .08) & (clv >= .8) & ~at_ara)
stat("at ARA (not buyable, for reference)", gapn, at_ara)
stat("ret1 in [3%,8%), clv>=.9, rvol>=1.5", gapn, (r1 >= .03) & (r1 < .08) & (clv >= .9) & (rvol >= 1.5))
stat("clv>=.95 & ret1>0 (closed on the high)", gapn, (clv >= .95) & (r1 > 0) & ~at_ara)
