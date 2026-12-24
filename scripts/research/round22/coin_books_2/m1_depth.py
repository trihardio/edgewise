"""What a market order really costs on Binance perps, measured on the live order book: share of the price paid away from the middle, by order size. One slow request a coin."""
import json, time, urllib.parse, urllib.request
from sim import *
import datetime as dt
Q = np.load(ME / "data/panel.npz", allow_pickle=True); cols = [str(c) for c in Q["cols"]]; side = Q["side"]; med = pd.Series(Q["med"][-1], cols)
def js(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=20).read())
live = {s["symbol"] for s in js("https://fapi.binance.com/fapi/v1/exchangeInfo")["symbols"] if s["status"] == "TRADING" and s["contractType"] == "PERPETUAL"}
meme = [c for c, s in zip(cols, side) if s > .01 and c in live]; rest = [c for c in med.sort_values(ascending=False).index if c in live and c not in meme][:200:3]; out = []
print("memecoins that trade today", len(meme), "of", int((side > .01).sum()))
for c in meme + rest:
    b = js(f"https://fapi.binance.com/fapi/v1/depth?symbol={urllib.parse.quote(c)}&limit=100"); time.sleep(.6); bid, ask = np.array(b["bids"], float), np.array(b["asks"], float); mid = (bid[0, 0] + ask[0, 0]) / 2; r = dict(coin=c, meme=c in meme, qv=med[c], half_spread=(ask[0, 0] - bid[0, 0]) / 2 / mid)
    for usd in (500, 1000, 5000, 20000):
        z = []
        for bk in (bid, ask):
            v = bk[:, 0] * bk[:, 1]; cum = np.cumsum(v); k = np.searchsorted(cum, usd)
            if k >= len(v): z.append(np.nan); continue
            w = v[:k + 1].copy(); w[k] = usd - (cum[k - 1] if k else 0); z.append(abs(usd / (w / bk[:k + 1, 0]).sum() / mid - 1))
        r[f"c{usd}"] = np.mean(z)
    out.append(r)
X = pd.DataFrame(out); X.to_parquet(ME / "data/depth_now.parquet"); print(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")); c = ["half_spread", "c500", "c1000", "c5000", "c20000"]
print("basis points a side (fee not included)"); print((X.groupby("meme")[c].quantile([.5, .9]) * 1e4).round(1).to_string()); big = X.qv >= 2e6; print("only coins over $2m a day"); print((X[big].groupby("meme")[c].quantile([.5, .9]) * 1e4).round(1).to_string(), X[big].groupby("meme").size().to_dict()); print("dearest memecoins, 1,000 dollars:", (X[X.meme].set_index("coin").c1000 * 1e4).nlargest(8).round(1).to_dict())
