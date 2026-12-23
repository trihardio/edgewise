"""Crypto trusts against the coin inside them (Yahoo daily from round 19 us_factory; coin = Binance perp close at 16:00 New York). -> data/trust.pkl
L = log(trust) - log(coin) + fee: the premium up to a constant. Long the trust when L sits under its own mean, short the coin perp against it."""
import duckdb, sys, numpy as np, pandas as pd, pathlib
from cef import st, yrs
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"; sys.path.insert(0, str(H.parents[1] / "round16/p2_data"))
CO = dict(GBTC="BTC", ETHE="ETH", GSOL="SOL", ZCSH="ZEC", BCHG="BCH", ETCG="ETC", GBAT="BAT", GLNK="LINK", LTCN="LTC", MANA="MANA", FILG="FIL", GLIV="LPT", HZEN="ZEN", GXLM="XLM", OBTC="BTC", GSUI="SUI", GTAO="TAO", GAVA="AVAX", GXRP="XRP", GDOG="DOGE")
if __name__ == "__main__":
    import panel
    y = duckdb.sql(f"select sym,d,o,h,l,c,v from '{U}/yh.parquet' where sym in ({','.join(repr(k) for k in CO)}) and d>='2019-09-01' order by sym,d").df(); y["d"] = pd.to_datetime(y.d); y = y.drop_duplicates(["sym", "d"])
    X = {k: y.pivot(index="d", columns="sym", values=k) for k in "ohlcv"}; ix = X["c"].index; at = (ix + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC") - pd.Timedelta(hours=1)   # hourly bar opening 15:00 NY closes at 16:00
    K = {}
    for c in sorted(set(CO.values())):
        try: h = panel.load(c + "USDT", "1h", "binance").close; h.index = pd.DatetimeIndex(h.index); h = h.tz_localize("UTC") if h.index.tz is None else h; K[c] = h.reindex(at).to_numpy()
        except Exception as e: print(c, repr(e)[:80])
    C = pd.DataFrame({t: K[c] for t, c in CO.items() if c in K}, ix); P = X["c"][C.columns]
    L = np.log(P) - np.log(C) + .0225 * ((ix - ix[0]).days.to_numpy() / 365)[:, None]
    print("days with both", L.notna().sum().to_dict()); print("biggest daily change of L", L.diff().abs().max().round(2).to_dict())
    pd.to_pickle(dict(P=P, C=C, L=L, H=X["h"][C.columns], Lo=X["l"][C.columns], V=X["v"][C.columns]), D / "trust.pkl")
    q = L.diff(); print("premium change: sd a day", q.std().round(3).to_dict()); print("lag-1 autocorrelation", {k: round(q[k].autocorr(1), 2) for k in q})
    for n in (5, 20, 60):
        dev = L - L.rolling(n).mean(); f = L.shift(-6) - L.shift(-1); b = [(dev[k].corr(f[k])) for k in L]; print(n, "corr of deviation with next 5 days (bought a day late)", np.round(b, 2))
