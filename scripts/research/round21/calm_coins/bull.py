"""Calm in Bulls: the calm minus wild book only while bitcoin is above its long average. `bull.py grid|checks`."""
from fresh import btcspot, bybit_only
from lib import *


def gate(b, n):
    g = (b > b.rolling(n, min_periods=n // 2).mean()).to_numpy()
    return np.r_[False, g[:-1]]


def weights(P, s, q, n, mq=2e6, top=100, b=None):
    U = P.uni(top, mq)
    if b is not None:
        U[:, P.btc] = False
    L, K = legs(P, P.sig(s), U, q, ql=.2)
    return .5 * (L - K), gate(pd.Series(P.c[:, P.btc]) if b is None else b, n)


if __name__ == "__main__":
    P = perps()
    if sys.argv[1] == "grid":
        out = {}
        for s in sys.argv[2].split(","):
            for q in (.2, .4):
                for n in (100, 150, 200, 300):
                    W, G = weights(P, s, q, n)
                    for st in (0, .5):
                        for ex in ("now", "keep"):
                            out[f"{s}|{q}|{n}|{st}|{ex}"] = run(P, W * G[:, None], stop=st, off=~G if ex == "now" else None)
        d = pd.DataFrame(out)
        d.to_parquet(HERE / f"data/bull_{sys.argv[2]}.parquet")
        for c in d:
            line(c, d[c], "bull", show=False)
    else:
        W, G = weights(P, "vol180", .2, 200)
        g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731
        idx0 = P.idx >= "2020-07-01"
        for nm, m in (("bull", G), ("bear", ~G)):
            hold_ = np.nan_to_num(P.ret) - P.fp
            u = m & idx0
            for leg, w in (("calm long", np.clip(W, 0, None)), ("wild short", np.clip(W, None, 0))):
                pr, fu = (w * np.nan_to_num(P.ret)).sum(1)[u], -(w * P.fp).sum(1)[u]
                print(nm, leg, "days", u.sum(), f"price {pr.mean() * 36500:+.0f}% a year, funding {fu.mean() * 36500:+.0f}%")
        for st in (0, .5):
            for tag, kw in (("", {}), ("costs x2", dict(k=2)), ("stop fills 3% worse", dict(stop_slip=.03)), ("biweekly", dict(H=14)), ("8 weeks", dict(H=56, K=8))):
                line(f"vol180 bull stop{st} {tag}", run(P, W * G[:, None], stop=st, **kw), "bull2")
            line(f"vol180 bull stop{st} a day late", run(P, np.vstack([W[:1] * 0, (W * G[:, None])[:-1]]), stop=st), "bull2")
            sh = []
            for j in range(1, 31):
                G2 = np.roll(G, j * len(G) // 31)
                x = run(P, W * G2[:, None], stop=st)
                sh.append(g(x[x.index >= "2020-07-01"]))
            print("   the same on/off pattern moved in time, 30 shifts: median sharpe", round(np.median(sh), 2), "best", round(max(sh), 2), "share above the real one", np.mean([z >= g(run(P, W * G[:, None], stop=st)["2020-07-01":]) for z in sh]).round(2))
        Q = bybit_only()
        b = pd.read_parquet(ROOT / "data/cache/binance_vision/spot_1d/BTCUSDT.parquet").close
        b.index = b.index.normalize()
        S = btcspot()
        for nm, X, mq, a in (("Bybit only", Q, 5e5, "2023-01-01"), ("BTC pairs", S, 1e5, "2018-01-01")):
            for s in ("vol90", "vol180"):
                for st in (0, .5):
                    W, G = weights(X, s, .2, 200, mq, b=b.reindex(X.idx).ffill())
                    G = np.r_[False, (b > b.rolling(200, min_periods=100).mean()).reindex(X.idx).fillna(False).to_numpy()[:-1]]
                    line(f"{nm} {s} bull stop{st} (bull {G.mean():.0%})", run(X, W * G[:, None], stop=st), "bull2", start=a)
