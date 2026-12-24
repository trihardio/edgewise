"""Does Gate give the same history today as on 23 December? And is the feed there for a live bot (one request a coin)?"""
import json, time, urllib.request
from base import *
o = pd.read_parquet(D / "gate_liq.parquet"); w = 0
for c in ("BTC", "SOL", "DOGE", "WIF", "PIPPIN", "AAVE"):
    t0 = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract={c}_USDT&interval=1d&limit=2000", headers={"User-Agent": "paper-research-reader"}), timeout=60)); x = pd.DataFrame(r); x["t"] = pd.to_datetime(x.time, unit="s"); x = x.set_index("t").astype(float, errors="ignore"); y = o[o.coin == c].set_index("t"); j = x.index.intersection(y.index)[:-1]
    d = {k: round(float((x.loc[j, k].astype(float) - y.loc[j, k].astype(float)).abs().max()), 4) for k in ("long_liq_usd", "short_liq_usd", "open_interest_usd", "long_users", "short_users", "lsr_account")}; print(c, len(x), x.index[0].date(), x.index[-1], "largest difference over", len(j), "days", d, round(time.time() - t0, 1), "s"); time.sleep(.5)
