"""Double-cost grids of the US, coin and Korea parts (IDX has out/idx8_2x.parquet), and the passive index of each market. watch2x.py us|coin|kr"""
import sys
mode = sys.argv[1]; sys.argv = [sys.argv[0], "none"]
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent
def save(d, n): t = ME / f"out/{n}.tmp"; pd.DataFrame(d).astype("f4").to_parquet(t); t.rename(ME / f"out/{n}.parquet")


if mode == "us":
    import us_book as U
    o = pd.read_parquet(ME / "data/etf_o.parquet").SPY; spy = (o.shift(-1) / o - 1).reindex(U.days[U.a:-1]).fillna(0); c = np.cumprod(1 + np.r_[0, spy.to_numpy()[:-1]]); up = c > pd.Series(c).rolling(200, min_periods=100).mean().fillna(0).to_numpy()   # known before the open of t
    X, G = {}, {}
    for m, x in U.M.items():
        for q in (.05, .1, .2):
            win = x > 1 - q
            for H in (5, 21, 63):
                for f, y in U.F.items():
                    z = U.rank(np.where(win, y, np.nan))
                    for keep in (.33, .2):
                        if q * keep < .015: continue
                        n = f"{m} {q} {f} {keep} H{H}"; W = U.weights(z > 1 - keep, H); X[n] = U.ret(W, 2.0)[0]
                        if H != 63: g = np.ones(len(U.days), "f4"); g[U.a:-1] = up; V = W * g[:, None]; G[n + " reg"] = U.ret(V)[0]
        print(m, len(X), flush=True)
    save(X, "us_book_2x"); save(G, "us_book_reg")
elif mode == "coin":
    import coin6 as C; W = C.ranks(C.RAW); save(C.grid(W, k=2.0), "coin6_2x"); b = C.P.net["binance:BTCUSDT"]; save({"BTC": b, "ALL": C.P.net.where(C.u).mean(axis=1)}, "coin_passive")
else:
    import kr1 as K; import idx8 as G; save(G.grid(K.A if hasattr(K, "A") else G.pct(K.raw), 2.0), "kr1_2x")
    rr = np.nan_to_num((K.o.ffill().shift(-1) / K.o.ffill() - 1).clip(-.35, .35).to_numpy()); save({"ALL": pd.Series(np.nan_to_num(np.nanmean(np.where(K.un, rr, np.nan), 1)), K.idx)["2016-07":]}, "kr_passive")
