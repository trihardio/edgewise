"""Is YES (up) dearer than its truth in some series? November only."""
from maker import *
R = {}
for name, S in (("c", "BTC ETH SOL XRP DOGE HYPE ZEC BNB NEAR".split()), ("m", ["GOLD", "SILVER", "WTI", "BRENT", "COPPER", "NATGAS", "PLATINUM", "PALLADIUM"]), ("fx", ["INX", "EURUSD", "USDJPY", "GBPUSD", "USDCAD", "AUDUSD"])):
    for s in S:
        j = load(name, [s]); j = j[(j.bid > 0) & (j.ask < 1)]; r = {"markets": j.t.nunique(), "yes rate": j.groupby("t").yes.first().mean(), "spread c": 100 * j.sp.mean()}
        for k in (1, 3, 6, 10): z = j[j.k == k]; d = (z.yes - z.mid); g = d.groupby(z.c.dt.date); m = d.mean(); e = g.sum() - m * g.size(); r[f"miss k{k} c"] = "%+.1f (%+.1f)" % (100 * m, d.sum() / np.sqrt((e ** 2).sum()))
        z = j[j.k.between(3, 11)]; b = z.bid - z.yes - fee(z.bid); r["NO at quote c"] = 100 * b.mean(); r["YES at quote c"] = 100 * (z.yes - z.ask - fee(z.ask)).mean(); R[s] = r
print(pd.DataFrame(R).T.round(3).to_string())
