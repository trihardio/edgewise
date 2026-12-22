"""All coins with a median day of at least $1m, up to rank 300: facts as ranks, plus raw levels and market state for the trees."""
from base import *
import feats
def build(P):
    u = P.uni(300, 1e6) & P.taker.rolling(7, min_periods=5).mean().notna() & P.vol.notna()
    ii, jj = np.where(u.to_numpy()); print(len(ii), u.sum(axis=1).groupby(P.idx.year).mean().round(0).to_dict())
    F = feats.facts(P)
    D = {"d": ii.astype(np.int16), "s": jj.astype(np.int16)}
    LV = ["ret1", "ret7", "ret30", "ret90", "high90", "low90", "vol30", "vol7", "fu1", "fu7", "tk7", "age", "size", "oi7", "oi_qv", "ls7", "volshock", "max30", "beta60", "pr7"]
    for k in list(F):
        x = F.pop(k).replace([np.inf, -np.inf], np.nan)
        if k in LV:
            D["L_" + k] = x.to_numpy(np.float32)[ii, jj]
        D[k] = (x.where(u).rank(axis=1, pct=True) - .5).to_numpy(np.float32)[ii, jj]
    D["rank"], D["vol"] = P.rank.to_numpy(np.float32)[ii, jj], P.vol.to_numpy(np.float32)[ii, jj]
    r = P.c.pct_change(fill_method=None).clip(-.5, .5); mk = r.where(P.uni(100)).mean(axis=1); b = r["binance:BTCUSDT"]
    st = {f"M_mk{n}": mk.rolling(n).sum() for n in (1, 7, 30, 90)} | {f"M_btc{n}": b.rolling(n).sum() for n in (1, 7, 30, 90)}
    st |= {"M_btcv": b.rolling(30).std(), "M_disp": r.where(P.uni(100)).std(axis=1).rolling(7).mean(), "M_fund": P.fund.where(P.uni(100)).mean(axis=1).rolling(7).mean(),
           "M_above": (P.c > P.c.rolling(50).mean()).where(P.uni(100)).mean(axis=1), "M_btc200": P.c["binance:BTCUSDT"] / P.c["binance:BTCUSDT"].rolling(200).mean() - 1}
    st = pd.DataFrame(st).astype(np.float32)
    for k in st:
        D[k] = st[k].to_numpy()[ii]
    for h in (1, 3, 7, 14, 28):
        y = np.zeros(P.net.shape); n = P.net.to_numpy()
        for i in range(1, h + 1):
            y[:-i] += n[i:]
            y[-i:] = np.nan
        D[f"y{h}"] = y[ii, jj].astype(np.float32)
    o = P.o.to_numpy(np.float32); hi = P.h.to_numpy(np.float32)                          # best price touched in the 14 days after the fill
    top = np.full(o.shape, np.nan, np.float32)
    for t in range(len(o) - 15):
        top[t] = np.nanmax(hi[t + 1:t + 15], 0) / o[t + 1] - 1
    D["up14"] = top[ii, jj]
    return pd.DataFrame(D)


if __name__ == "__main__":
    build(Panel()).to_parquet(ME / "data/wide.parquet")
