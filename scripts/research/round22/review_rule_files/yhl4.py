"""Year-High Leaders: the biggest trades against the exchange's own prices, results without them, and unknown opens."""
import numpy as np, pandas as pd
from yhl import *
t = pd.read_csv(H / "data/yhl_trades.csv", parse_dates=["buy", "sell"]); o = pd.read_parquet(H.parent / "idx_dead/data/official.parquet", columns=["date", "code", "prev", "open", "high", "low", "close", "volume"])
o["date"] = pd.to_datetime(o.date); y = o.date.dt.year; tr = o.volume > 0
print("official open missing, share of traded bars", ((o.open <= 0) & tr).groupby(y).sum().div(tr.groupby(y).sum()).round(3).to_dict())
q = o.set_index(["code", "date"]).sort_index(); t["gain"] = t["size"] * t.ret
b = t.sort_values("ret", ascending=False).head(12)
for _, r in b.iterrows():
    v = [f"{d.date()} o{q.open.get((r.sym, d), np.nan):.0f} h{q.high.get((r.sym, d), np.nan):.0f} l{q.low.get((r.sym, d), np.nan):.0f} c{q.close.get((r.sym, d), np.nan):.0f}" for d in (r.buy, r.sell)]; print(r.sym, f"{100 * r.ret:.0f}%", *v)
print("gain share of the best 10 trades", round(t.nlargest(10, "ret").ret.sum() / t.ret.sum(), 2), "top 10 names by year", t[t.ret > .5].groupby(t.buy.dt.year).size().to_dict())
s, ex = signals()
def go(n, sg, **k):
    M = pd.concat([run(sg, ex, seed=i, start="2013-01-02", **k) for i in range(5)], axis=1); print(n, stats(M.mean(axis=1)))
drop = t.nlargest(10, "ret").sym.unique(); z = s.copy(); z[:, np.isin(SYM, drop)] = False; go(f"without the {len(drop)} names of the best ten trades (hindsight, a lower bound)", z)
# unknown opens: pay the higher of close and table open
un = np.zeros_like(Z["C"], bool); di = {d: i for i, d in enumerate(DAY)}; si = {c: j for j, c in enumerate(SYM)}; w = o[(o.open <= 0) & tr]
a = w.date.map(di); c = w.code.map(si); ok = a.notna() & c.notna(); un[a[ok].astype(int), c[ok].astype(int)] = True
un |= (Z["O"] == Z["C"]) & (DAY < "2020-01-02")[:, None]; go("as written", s); O0 = Z["O"].copy()
nx = np.zeros_like(s); nx[:-1] = s[:-1] & ~un[1:]; go("buys only where a real open was printed", nx)
Z["O"] = np.where(un, Z["H"], O0); go("unknown open: buy AND sell at the day's high (wrong for sells)", s); Z["O"] = np.where(un, Z["C"], O0); go("unknown open filled at that day's close", s); Z["O"] = O0
