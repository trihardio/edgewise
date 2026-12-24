"""Part 1. Where the money sits, what one failed exchange costs, and trade facts for the chains saved by p1_grid.py. Usage: p1_fail.py name ..."""
import sys
import numpy as np, pandas as pd
import p1lib as pl
cc = pl.cc; have = [v for v, n in pl.NEW.items() if len(list((pl.D / f"fund_{n}").glob("*.parquet"))) > 50]; pl.load(have)
rng = np.random.default_rng(0)
for n in sys.argv[1:]:
    Z = pd.read_pickle(pl.D / f"c_{n}.pkl"); k = dict(Z["k"]); xc, gs = k.pop("xcap", None), k.pop("gapstop", None); U, TR = [], []
    for y, g in Z["pick"].items():
        if y > 2026: continue
        N, g = int(g[0]), (int(g[1]), int(g[2]), float(g[3]), bool(g[4])); pre = cc.prep(N, sv=("spot", "gs", "bs"), **k); u, t = [], []
        r = pl.run(pre, pl.cands(pre, g[1]), *g, xcap=xc, gapstop=gs, use=u, trades=t); u = pd.DataFrame(u, pl.IDX[pl.IDX.get_loc(pd.Timestamp("2020-01-01", tz="UTC")):][:len(u)])
        assert abs(r - Z["G"][Z["pick"][y]]).max() < 1e-12
        U.append(u[u.index.year == y]); TR += [h for h in t if pl.IDX[h["d0"]].year == y]
    U = pd.concat(U); r = Z["r"]; T = pd.DataFrame(TR); T["net"] = T.pnl / T.n0
    print(f"\n== {n}: trades {len(T)}, coins {T.c.nunique()}, entry days {T.d0.nunique()}, won {100 * (T.pnl > 0).mean():.0f}%, average {100 * T.net.mean():.2f}% of the coin's value, closed {T.why.value_counts().to_dict()}")
    print("   short leg on", T.p.value_counts().to_dict(), "| spot on", T.s.value_counts().to_dict())
    print("   money at each exchange, % of the account, mean 2025-26:", {x: round(100 * float(U[x]["2025":].mean())) for x in pl.NAMES}, "| highest day:", {x: round(100 * float(U[x].max())) for x in pl.NAMES})
    loss = pd.DataFrame({x: U[x] + .15 * U["n_" + x] for x in pl.NAMES})                # all money there, and the bare legs elsewhere move 15% against the book before they are closed
    print("   lost if it fails (its money + 15% of the bare legs), mean / worst day 2025-26:", {x: (round(100 * float(loss[x]["2025":].mean())), round(100 * float(loss[x]["2025":].max()))) for x in pl.NAMES})
    w = r.to_numpy(); S = []; L = {x: loss[x].reindex(r.index).fillna(0).clip(upper=.99).to_numpy() for x in pl.NAMES}
    for _ in range(4000):                                                                # each exchange fails with a chance of 3% a year (Binance 1%); the loss is that day's
        q = w.copy()
        for x in pl.NAMES:
            t = rng.exponential(365 / (.01 if x == "BIN" else .03))
            if t < len(q): q[int(t)] = (1 + q[int(t)]) * (1 - L[x][int(t)]) - 1
        S.append(((1 + q).prod() ** (365 / len(q)) - 1) * 100)
    print("   a year with failures drawn at 3% a year an exchange (Binance 1%): mean", round(np.mean(S), 1), "median", round(np.median(S), 1), "5th percentile", round(np.percentile(S, 5), 1), "| without failures", round(((1 + w).prod() ** (365 / len(w)) - 1) * 100, 1))
    T.assign(coin=[cc.C[i] for i in T.c]).drop(columns=["hl"], errors="ignore").to_parquet(pl.D / f"t_{n}.parquet")
