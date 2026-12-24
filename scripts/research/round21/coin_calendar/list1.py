"""Calendar posts 'Listing on <venue>': the coin after the post, by age of its perp, venue, number of listings that week, run-up."""
from cc import *
z = pd.read_parquet(D / "calx.parquet"); z = z[z.cat == "listing"].copy(); fst = np.array([hour(t) for t in C.first_traded_bar]); z["age"] = (z.pubh - fst[z.i.values]) / 24
z["ven"] = z.title.str.extract(r"(?i)list(?:ing|ed) on\s+(.+)$")[0].str.strip()
z = z.drop_duplicates(["i", "id", "title"]).sort_values("pubh"); print(len(z), z.ven.value_counts().head(24).to_dict())
z["h"] = z.pubh; z["dd"] = z.h // 24
g = z.groupby(["i", "dd"]).agg(h=("h", "min"), nv=("ven", "nunique"), age=("age", "first"), ven=("ven", lambda s: "|".join(map(str, s)))).reset_index()
g = panel(g[["i", "h", "nv", "age", "ven"]]); g["prev"] = g.groupby("i").h.diff().fillna(99999) / 24; g.to_parquet(D / "listing_ev.parquet")
L = lambda q, t: line(q, t, pre=(72, 24), post=(6, 24, 72, 168))
L(g, "all")
for a, b in ((-1, 3), (3, 14), (14, 45), (45, 120), (120, 365), (365, 9999)): L(g[(g.age >= a) & (g.age < b)], f"perp age {a}-{b} d")
o = g[g.age >= 45]
L(o[o.nv == 1], "45d+, one venue"); L(o[o.nv > 1], "45d+, 2+ venues"); L(o[o.prev < 14], "45d+, another in 14 d"); L(o[o.prev >= 14], "45d+, first in 14 d"); L(o[o.p24 > .1], "45d+, up 10% in 24h"); L(o[o.p24 < 0], "45d+, down in 24h")
big = "Binance|Coinbase|Upbit|Bithumb|Kraken|Robinhood|OKX|Bybit"
L(o[o.ven.str.contains(big)], "45d+, big venue"); L(o[~o.ven.str.contains(big)], "45d+, small venue")
for v in ("Binance", "Coinbase", "Upbit", "Bithumb", "Kraken", "OKX", "Bybit", "KuCoin", "Gate", "MEXC", "Bitget", "HTX|Huobi", "BingX", "CoinEx", "LBank", "WEEX|BitMart|XT|Poloniex|HashKey|Bitrue|Bitvavo|Crypto.com|Robinhood"): L(o[o.ven.str.contains(v)], "45d+ " + v)
for y, q in o.groupby("y"): L(q, f"45d+ {y}")
for y, q in g[g.age < 45].groupby("y"): L(q, f"young {y}")
