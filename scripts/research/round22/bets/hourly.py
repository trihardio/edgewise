"""Frozen part twelve. hourly.py dl SERIES.. | hourly.py read SERIES.."""
from lib import *
P = {"KXPALLADIUMH": "XPDUSDT", "KXPLATINUMH": "XPTUSDT", "KXSILVERH": "XAGUSDT", "KXGOLDH": "XAUUSDT", "KXWTIH": "CLUSDT"}
def pick(s):
    L = pd.read_parquet(D / "data/wide/list_comm.parquet"); L = L[(L.s == s) & L.r.isin(["yes", "no"]) & (L.st == "greater")].drop_duplicates("t").copy(); L["x"] = pd.to_numeric(L.x.str.replace(",", ""), errors="coerce"); L = L[L.close - L.open == 7200] if (L.close - L.open == 7200).mean() > .5 else L; x = L.groupby("close").x.first(); d = np.log(x).diff().abs().where(x.index.to_series().diff() <= 7200); s_ = d.rolling(60, min_periods=8).mean() * 1.25
    prev = pd.DataFrame({"p": x.shift(1), "pc": x.index.to_series().shift(1), "sd": s_.shift(1)}); L = L.join(prev, on="close"); return L[(np.log(L.f / L.p).abs() < 3 * L.sd) & (L.close - L.pc <= 7200)]
if __name__ == "__main__":
    for s in sys.argv[2:]:
        L = pick(s); f = D / f"data/hourly_{s}.parquet"
        if sys.argv[1] == "dl":
            from kal import get, fl
            print(s, "markets", len(L), "hours", L.close.nunique(), "window", (L.close - L.open).value_counts().head(3).to_dict(), flush=True); R = []
            if f.exists(): continue
            for c, g in L.groupby("close"):
                for i in range(0, len(g), 100):
                    for m in get("/markets/candlesticks", market_tickers=",".join(g.t[i:i + 100]), start_ts=int(c) - 3600, end_ts=int(c), period_interval=1)["markets"]: R += [(m["market_ticker"], z["end_period_ts"], fl(z["yes_bid"]["close_dollars"]), fl(z["yes_ask"]["close_dollars"]), fl(z["volume_fp"])) for z in m["candlesticks"]]
            pd.DataFrame(R, columns="t ts bid ask vol".split()).to_parquet(f); print(s, "rows", len(R), flush=True)
