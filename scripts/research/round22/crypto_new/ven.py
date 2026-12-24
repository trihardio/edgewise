"""Listings and delistings by coin over 40 exchanges, as Tardis.dev saw them (data/venues.parquet): how many places trade a coin, where it was added, where it was dropped."""
from base import *
import re
PERP = "binance-futures bybit okex-swap huobi-dm-linear-swap gate-io-futures phemex kucoin-futures bitget-futures woo-x hyperliquid dydx dydx-v4 crypto-com coinbase-international cryptofacilities ftx bitmex bitfinex-derivatives deribit".split()
SPOT = "binance coinbase kraken okex huobi gate-io upbit kucoin bybit-spot bitget bitfinex poloniex gemini bitstamp binance-us ascendex okcoin hitbtc".split()
QUOTE = "USDT USDC USD BUSD FDUSD TUSD EUR KRW BTC ETH PERP XBT".split()
def base(ex, i, typ):
    s = i.upper()
    if ex in ("bitfinex", "bitfinex-derivatives"): s = s.split(":")[0].replace("F0", "")
    if ex == "cryptofacilities": s = re.sub(r"^(PF|PI|FI|FF|PV)_", "", s); s = s.split("_")[0]
    if ex == "crypto-com" and typ == "perpetual": s = re.sub(r"[-_]?PERP.*$", "", s)
    if ex == "upbit": s = s.split("-")[-1]
    s = re.sub(r"(-SWAP|_UMCBL|_CMCBL|_DMCBL|-PERP|/USDT:USDT|:USDT)$", "", s); s = re.sub(r"^(PERP_|SPOT_)", "", s); p = re.split(r"[-_/ ]", s)
    if len(p) > 1 and p[0]: s = p[0]
    else:
        for q in ("USDTM", "USDCM", "USDM", *QUOTE):
            if s.endswith(q) and len(s) > len(q): s = s[:-len(q)]; break
    s = {"XBT": "BTC", "XDG": "DOGE"}.get(s, s); m = re.match(r"^(1000000|10000|1000)(?=[A-Z])", s); s = s[m.end():] if m else s; return re.sub(r"(?<=[A-Z])(1000000|10000|1000)$", "", s)
def table():
    v = pd.read_parquet(D / "venues.parquet"); v = v[((v.ex.isin(PERP)) & (v.type.isin(["perpetual"]))) | (v.ex.isin(SPOT) & v.type.eq("spot")) ]
    v["kind"] = np.where(v.ex.isin(PERP) & v.type.eq("perpetual"), "perp", "spot"); v["since"], v["to"] = (pd.to_datetime(v[c], utc=True, format="ISO8601").dt.tz_localize(None).dt.normalize() for c in ("since", "to")); v["coin"] = [base(a, b, c) for a, b, c in zip(v.ex, v.id, v.type)]
    g = v.groupby(["ex", "kind", "coin"]).agg(since=("since", "min"), to=("to", lambda x: x.max() if x.notna().all() else pd.NaT)).reset_index()   # a coin leaves a venue when its last pair goes
    n = g.groupby(["ex", "since"]).coin.transform("size"); g["real"] = n <= 15   # 16 or more coins on one day = the recording began, not a listing
    nt = g[g.to.notna()].groupby(["ex", "to"]).coin.transform("size"); g["real_out"] = False; g.loc[nt.index, "real_out"] = nt <= 25   # a whole venue closing says nothing about a coin
    return g
if __name__ == "__main__":
    g = table(); P = Pan("2020-01-01"); g.to_parquet(D / "venue_coins.parquet"); k = g[g.coin.isin(set(P.coin))]
    print("venues", g.ex.nunique(), "coins", g.coin.nunique(), "panel coins found", k.coin.nunique(), "of", len(set(P.coin)), "missing", sorted(set(P.coin) - set(g.coin))[:20])
    bf = k[(k.ex == "binance-futures")].set_index("coin").since; f = pd.Series({c: P.idx[np.argmax(~np.isnan(P.o[:, i]))] for i, c in enumerate(P.coin)}); d = (bf - f.reindex(bf.index)).dt.days; print("binance-futures listing date minus our first bar, days: median", d.median(), "within 2 days", (d.abs() <= 2).mean().round(2))
    print("real listings of panel coins by year\n", k[k.real].groupby([k.since.dt.year, "kind"]).size().unstack().to_string()); print("real drops by year\n", k[k.real_out].groupby([k.to.dt.year, "kind"]).size().unstack().to_string())
    print("drops by venue", k[k.real_out].groupby("ex").size().sort_values(ascending=False).to_dict()); print("mass days", g[~g.real].groupby(["ex", "since"]).size().sort_values(ascending=False).head(12).to_dict())
