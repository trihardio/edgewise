"""The same rules where nobody looked: Binance pairs quoted in BTC (2017-20, dead ones included), and coins only Bybit has (2021-26)."""
import glob

from lib import *


def btcspot():
    d = {}
    btc = pd.read_parquet(ROOT / "data/cache/binance_vision/spot_1d/BTCUSDT.parquet")
    btc.index = btc.index.normalize()
    for f in sorted(glob.glob(str(HERE / "data/spotbtc/*.parquet"))):
        s = Path(f).stem[:-3]
        x = pd.read_parquet(f)
        if len(x) < 60 or s in STABLE or s.endswith(("UP", "DOWN", "BULL", "BEAR")):
            continue
        x.index = x.index.normalize()
        d[s] = x[~x.index.duplicated()]
    idx = pd.date_range("2017-07-14", "2020-12-31", tz="UTC")
    g = lambda k: pd.DataFrame({s: x[k] for s, x in d.items()}).reindex(idx)  # noqa: E731
    b = btc.reindex(idx)
    P = dict(open=g("open"), high=g("high"), close=g("close"), qv=g("qv").mul(b.close.bfill(), axis=0))
    tick = P["close"].rolling(30, min_periods=1).median() < 100e-8                  # under 100 ticks the price itself jumps 1% or more a tick
    P["qv"] = P["qv"].where(~tick, 1.)
    for k, v in (("open", 1.), ("high", 1.), ("close", 1.), ("qv", 1e12)):
        P[k].insert(0, "BTC", v)
    n = P["close"].shape[1]
    return Panel(P, [0] * n, [1] + [0] * (n - 1), fee=1e-3)


def bybit_only():
    c = pd.read_parquet(R17 / "close.parquet")
    u = pd.read_csv(R / "round16/p2_data/universe.csv", low_memory=False)
    bad = set(u[u.not_a_coin].symbol)
    keys = [k for k in c if k.startswith("bybit:") and k[6:] not in bad]
    btc = "binance:BTCUSDT"
    d = {}
    for k, f in (("open", "open"), ("high", "high"), ("close", "close"), ("qv", "qv"), ("fp", "fund_pnl")):
        d[k] = pd.read_parquet(R17 / f"{f}.parquet").reindex(columns=[btc, *keys])
        d[k].columns = [k_.split(":")[1] for k_ in d[k]]
    cl = pd.read_csv(R / "round20/statarb/data/coins.csv")
    memes = set(cl[cl.cls == "meme"].symbol)
    n = [s in memes for s in d["close"]]
    return Panel(d, n, [1] + [0] * (len(n) - 1), fee=5.5e-4)


if __name__ == "__main__":
    for nm, P, mq, st in (("BTC pairs 2017-20", btcspot(), 1e5, "2017-10-01"), ("Bybit only", bybit_only(), 5e5, "2022-01-01")):
        for s, top in (("vol30", 100), ("vol90", 100), ("vol90", 200), ("vol180", 100)):
            U = P.uni(top, mq); U[:, P.btc] = False
            S = P.sig(s)
            L, K = legs(P, S, U)
            _, K4 = legs(P, S, U, .4)
            M = np.vstack([U[:1] * 0., norm(U.astype(float))[:-1]])
            n = pd.Series(U.sum(1), P.idx).resample("YE").mean().round().astype(int).tolist()
            print(nm, "coins", n)
            for tag, W, kw in (("before costs", L - K, dict(k=0)), ("plain", L - K, {}), ("stop50", L - K, dict(stop=.5)), ("many shorts stop50", L - K4, dict(stop=.5)), ("short market", L - M, {}),
                               ("market stop50 on itself", M - M, {}), ("calm alone", 2 * L, {}), ("market alone", 2 * M, {})):
                if "itself" not in tag:
                    line(f"{nm} {s} top{top} {tag}", run(P, .5 * W, **kw), "fresh", start=st)
