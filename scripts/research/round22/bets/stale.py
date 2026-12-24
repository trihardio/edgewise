"""Tonight's order books every 8 s: when Binance has moved and the Kalshi quote has not, is the best price worth taking, now and 8 s later? stale.py FROM TO (local HH:MM)"""
import json, datetime as dt
from scipy.stats import norm
from lib import *
a, z = [dt.datetime.combine(dt.date(2026, 12, 24), dt.time(*map(int, x.split(":")))).timestamp() for x in sys.argv[1:3]]; CO = "BTC ETH SOL XRP DOGE HYPE ZEC BNB NEAR".split(); MET = {"GOLD": "XAUUSDT", "SILVER": "XAGUSDT", "WTI": "CLUSDT", "COPPER": "COPPERUSDT", "NATGAS": "NATGASUSDT"}
R = []
for l in open(D / "data/live_1224_1931.jsonl"):
    j = json.loads(l)
    if not a <= j["a"] < z: continue
    for t, (y, n) in j["books"].items():
        c = t[2:].split("15M")[0]; s = MET.get(c, f"{c}USDT")
        if c not in CO + list(MET) or not y or not n or s not in j["px"]: continue
        p = j["px"][s]; R.append((t, c, j["b"], j["c"], float(y[-1][0]), 1 - float(n[-1][0]), float(y[-1][1]), float(n[-1][1]), (float(p[0]) + float(p[1])) / 2))
q = pd.DataFrame(R, columns="t c b tc bid ask bs as_ px".split()).sort_values(["t", "b"]); q["end"] = (q.b // 900 + 1) * 900; q["rem"] = q.end - q.b - 30; q = q[(q.rem > 45) & (q.rem < 840) & (q.bid > .02) & (q.ask < .98)]; q["mid"] = (q.bid + q.ask) / 2
r = q.sort_values("b").groupby("c").px.apply(lambda x: np.log(x).diff().abs().clip(upper=.01)); lr = q.sort_values(["c", "b"]); lr["r"] = np.log(lr.px).groupby(lr.c).diff(); lr["dtm"] = lr.b.groupby(lr.c).diff(); ok = lr[(lr.dtm < 20)]; sig = (ok.r ** 2).groupby(ok.c).sum() / ok.dtm.groupby(ok.c).sum(); q["s"] = np.sqrt(q.c.map(sig))
g = q.groupby("t"); print("snapshots", q.b.nunique(), "markets", q.t.nunique(), "median gap s", round(g.b.diff().median(), 1)); print("spread c, contracts at the best price:\n", pd.DataFrame({"spread": 100 * (q.ask - q.bid).groupby(q.c).mean(), "bid size": q.bs.groupby(q.c).median(), "ask size": q["as_"].groupby(q.c).median(), "usd at ask": (q["as_"] * q.ask).groupby(q.c).median()}).round(1).T.to_string())
for lag in (1, 2, 4):
    pz, pr, pp, pb = [g[x].shift(lag) for x in ("mid", "rem", "px", "b")]; near = q.b - pb < 12 * lag
    fair = norm.cdf(norm.ppf(pz.clip(.01, .99)) * np.sqrt(pr / q.rem) + np.log(q.px / pp) / (q.s * np.sqrt(q.rem))); q["edge_y"] = fair - q.ask - fee(q.ask); q["edge_n"] = q.bid - fair - fee(q.bid)
    m1, m4 = g.mid.shift(-1), g.mid.shift(-4); a1, b1 = g.ask.shift(-1), g.bid.shift(-1); d = (fair - q.mid)[near]; x = (m4 - q.mid)[near]; k = d.notna() & x.notna(); print(f"lag {lag}: quote moves {np.polyfit(d[k], x[k], 1)[0]:+.2f} of the gap in the next 32 s, corr {np.corrcoef(d[k], x[k])[0, 1]:+.2f}, gap sd {100 * d.std():.1f}c")
    for ed in (0, .01, .02, .04):
        u, v = near & (q.edge_y > ed), near & (q.edge_n > ed); now = pd.concat([m4 - q.ask - fee(q.ask)])[u], (q.bid - m4 - fee(q.bid))[v]; late = (m4 - a1 - fee(a1))[u], (b1 - m4 - fee(b1))[v]; n = pd.concat(now).dropna(); l = pd.concat(late).dropna()
        if len(n) > 5: print(f"   edge > {ed}: {len(n)} signals in {q.t[n.index].nunique()} markets; worth 32 s later: taken now {100 * n.mean():+.1f}c, taken 8 s later {100 * l.mean():+.1f}c")
