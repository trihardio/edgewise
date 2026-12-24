"""Live order books: what it costs (half spread + depth) to sell or buy $5,000 and $20,000 of a perp on Gate, MEXC, KuCoin and Binance. 40 coins drawn from Gate's liquid small coins."""
import json, random, time
from pathlib import Path
import numpy as np, pandas as pd, requests
H = Path(__file__).resolve().parent; D = H / "data"; S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
J = lambda k: (lambda j: j if isinstance(j, list) else j["data"])(json.loads((D / f"lists/{k}.json").read_text()))
g = {x["contract"][:-5]: float(x["volume_24h_settle"]) for x in J("gate_tick")}; gm = {x["name"][:-5]: float(x["quanto_multiplier"]) for x in J("gate_perp")}
mx = {x["symbol"][:-5]: x["contractSize"] for x in J("mexc_perp") if x["symbol"].endswith("_USDT")}; mf = {x["symbol"][:-5]: x["takerFeeRate"] for x in J("mexc_perp")}
kc = {x["baseCurrency"]: (abs(x["multiplier"]), x["takerFeeRate"]) for x in J("kc_perp") if x["quoteCurrency"] == "USDT"}
spot = set(pd.read_parquet(H.parents[1] / "round20/carry/data/p_gs_o.parquet").columns)
L = [c for c in sorted(g, key=lambda c: -g[c]) if c in spot and c in mx and c in kc][5:150]; random.Random(1).shuffle(L); L = L[:40]


def js(u):
    r = S.get(u, timeout=20); time.sleep(.25); return r.json()


def cost(a, usd):
    a = np.array(a, float); v = (a[:, 0] * a[:, 1]).cumsum(); k = np.searchsorted(v, usd)
    if k >= len(a): return np.nan
    q = np.r_[a[:k, 1], (usd - (v[k - 1] if k else 0)) / a[k, 0]]; return (a[:k + 1, 0] * q).sum() / q.sum()


rows = []
for c in L:
    for v in ("gate", "mexc", "kucoin", "binance"):
        try:
            if v == "gate": j = js(f"https://api.gateio.ws/api/v4/futures/usdt/order_book?contract={c}_USDT&limit=50"); b, a = [[[float(x["p"]), float(x["s"]) * gm[c]] for x in j[k]] for k in ("bids", "asks")]
            elif v == "mexc": j = js(f"https://contract.mexc.com/api/v1/contract/depth/{c}_USDT?limit=50")["data"]; b, a = [[[x[0], x[1] * mx[c]] for x in j[k]] for k in ("bids", "asks")]
            elif v == "kucoin": j = js(f"https://api-futures.kucoin.com/api/v1/level2/depth100?symbol={c}USDTM")["data"]; b, a = [[[float(x[0]), x[1] * kc[c][0]] for x in j[k]] for k in ("bids", "asks")]
            else: j = js(f"https://fapi.binance.com/fapi/v1/depth?symbol={c}USDT&limit=100"); b, a = [[[float(x[0]), float(x[1])] for x in j[k]] for k in ("bids", "asks")]
            mid = (b[0][0] + a[0][0]) / 2
            for u in (5e3, 2e4): rows.append((c, v, u, g[c], (mid / cost(b, u) - 1) * 1e4, (cost(a, u) / mid - 1) * 1e4))
        except (KeyError, IndexError, TypeError, ValueError, requests.RequestException) as e: rows.append((c, v, 0, g[c], np.nan, np.nan))
x = pd.DataFrame(rows, columns=["c", "v", "usd", "gvol", "sell", "buy"]); x.to_parquet(D / "books_live.parquet"); x["bps"] = (x.sell + x.buy) / 2; x["thin"] = x.gvol < 2e6
print(x[x.usd > 0].groupby(["v", "usd"]).bps.describe(percentiles=[.5, .75, .9]).round(1)); print(x[x.usd == 5e3].groupby(["v", "thin"]).bps.median().round(1).to_dict(), "no data", x[x.usd == 0].v.value_counts().to_dict())
print("fees: gate taker", pd.Series([x["taker_fee_rate"] for x in J("gate_perp")]).value_counts().head(3).to_dict(), "mexc", pd.Series(mf).value_counts().head(4).to_dict(), "kucoin", pd.Series([k[1] for k in kc.values()]).value_counts().head(3).to_dict())
print("mexc api allowed", pd.Series([x.get("apiAllowed") for x in J("mexc_perp")]).value_counts().to_dict())
