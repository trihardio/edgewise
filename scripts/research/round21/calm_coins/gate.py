"""When to run it: the spread only in some markets, on perps 2020-26 and on Binance's BTC pairs 2017-20 (never used before this lab)."""
from fresh import btcspot
from lib import *

for nm, P, mq, st in (("perps", perps(), 2e6, "2020-07-01"), ("BTC pairs", btcspot(), 1e5, "2017-10-01")):
    U = P.uni(100, mq)
    if nm != "perps":
        U[:, P.btc] = False
        b = pd.read_parquet(ROOT / "data/cache/binance_vision/spot_1d/BTCUSDT.parquet").close
        b.index = b.index.normalize()
        b = b.reindex(P.idx).ffill()
    else:
        b = pd.Series(P.c[:, P.btc], P.idx)
    C = pd.DataFrame(P.c)
    up = (C > C.rolling(50, min_periods=40).mean()).to_numpy() & U
    br = pd.Series(up.sum(1) / np.maximum(U.sum(1), 1))
    g = {"always": np.ones(len(b)), "BTC under 200-day": (b < b.rolling(200, min_periods=100).mean()).to_numpy(), "BTC over 200-day": (b > b.rolling(200, min_periods=100).mean()).to_numpy(),
         "breadth under 40%": (br < .4).to_numpy(), "breadth over 60%": (br > .6).to_numpy()}
    for s in ("vol90", "vol180"):
        S = P.sig(s)
        L, K = legs(P, S, U)
        f = pd.Series(np.nansum((L - K) * np.nan_to_num(P.ret), 1))
        for n in (30, 90):                                    # was the spread itself paying lately? row t of f is known at t+1
            g[f"spread paid last {n} days"] = (f.rolling(n).sum() > 0).to_numpy()
        for k, v in g.items():
            G = np.r_[0, v[:-1].astype(float)][:, None]
            for stop in (0, .5):
                line(f"{nm} {s} {k} stop{stop}", run(P, .5 * G * (L - K), stop=stop), "gate", start=st)
