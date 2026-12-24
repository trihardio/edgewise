"""Grid on Binance perps for the yearly choice, and random coins with the same sizes, stop and holding. `grid.py g <signal>` or `grid.py r <seed0> <n>`."""
from lib import *

P = perps()
if sys.argv[1] == "g":
    s = sys.argv[2]
    S, f7, out = P.sig(s), P.roll(P.fp, 7, "sum", 5), {}
    for top in (100, 200):
        U = P.uni(top)
        for q in (.1, .2, .4):
            L, K = legs(P, S, U, q, ql=max(q, .2))
            for stop in (0, .25, .5):
                for H in (14, 28):
                    out[f"{s}|{top}|{q}|{stop}|{H}"] = run(P, .5 * L - .5 * K, H=H, stop=stop)
        L, K = legs(P, S, U & (f7 > -.002), .4, ql=.2)
        for stop in (0, .5):
            out[f"{s}|{top}|fund|{stop}|28"] = run(P, .5 * L - .5 * K, stop=stop)
    d = pd.DataFrame(out)
    d.to_parquet(HERE / f"data/grid_{s}.parquet")
    for c in d:
        line(c, d[c], "grid", show=False)
else:
    s0, n = int(sys.argv[2]), int(sys.argv[3])
    U, out = P.uni(100) & ~np.isnan(P.sig("vol180")), {}
    for j in range(s0, s0 + n):
        S = pd.DataFrame(np.random.default_rng(j).random((len(P.c) // 90 + 1, len(P.cols)))).loc[np.arange(len(P.c)) // 90].to_numpy()   # a coin keeps its draw 90 days
        L, _ = legs(P, S, U, .2)
        _, K = legs(P, S, U, .4)
        out[j] = run(P, .5 * L - .5 * K, stop=.5)
        out[f"{j} nostop"] = run(P, .5 * L - .5 * K)
    pd.DataFrame(out).rename(columns=str).to_parquet(HERE / f"data/rand_{s0}.parquet")
