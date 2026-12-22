"""Effective half-spread of SOL_USDC options by |delta| from REAL prints with Deribit's own mark: median |price-mark|/mark, vs the ETH table."""
from eng import *
from fetch_tape import json, urllib
from scipy.stats import norm
import time
rng = np.random.default_rng(0); R = []
for d in rng.choice(pd.date_range("2024-12-01", "2026-12-10", freq="D", tz="UTC"), 45, replace=False):
    t = int(pd.Timestamp(d).timestamp() * 1000) + 8 * 3600000
    u = f"https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time?currency=USDC&kind=option&start_timestamp={t}&end_timestamp={t + 6*3600000}&count=1000&include_old=true"
    x = json.loads(urllib.request.urlopen(u, timeout=60).read())["result"]["trades"]; R += [r for r in x if r["instrument_name"].startswith("SOL_USDC")]; time.sleep(.4)
D = pd.DataFrame(R); n = D.instrument_name.str.split("-", expand=True); K = n[2].str.replace("d", ".").astype(float); E = pd.to_datetime(n[1], format="%d%b%y") + pd.Timedelta(hours=8); T = (E - pd.to_datetime(D.timestamp, unit="ms")).dt.total_seconds() / 86400 / 365
s = D.iv / 100 * T ** .5; dl = norm.cdf(np.log(D.index_price / K) / s + s / 2); D["ad"] = np.minimum(dl, 1 - dl); D["hs"] = (D.price - D.mark_price).abs() / D.mark_price; D["b"] = pd.cut(D.ad, sim.DBUCKETS, labels=False); D["tb"] = np.where(T * 365 < 10, 0, 1)
D = D[T > 1 / 365]; g = D.groupby(["b", "tb"]).hs.agg(["median", "mean", "size"]); g["eth"] = [coin("ETH").cal.hs[b, t] for b, t in ((int(a), int(e)) for a, e in g.index)]; g["ratio"] = g["median"] / g.eth; print(len(D)); print(g.round(3).to_string())
