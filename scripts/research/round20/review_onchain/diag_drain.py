import sys, time
import numpy as np, pandas as pd
from drain import *
from drain import SC, SQ, PC
coins, q, u = load(); s, r, f, ok = market(coins); t0 = time.time()
def go(name, q=q, u=u, ok=ok, r=r, f=f, cost=.0015, lag=0, ex=None, jump=.25, minusd=5e5, **k):
    V = versions(q, u, ok, ex, jump, minusd, lag); (n, g, c, fu), W, p, R = chain(V, r, f, cost, **k); print(f"{name:34s}", *(f"{a} {b}" for a, b in st(n).items()), "| gross", st(g)["cagr"], flush=True); return n, g, c, fu, W, R
prev = lambda a: np.vstack([a[:1] * np.nan, a[:-1]])
part = sys.argv[1]
if part == "a":
    n, g, c, fu, W, R = go("base (perp returns)")
    i = D.get_loc("2024-01-01")
    print("long leg gross", st(book(np.clip(W, 0, 1), r, f, 0)[1])["cagr"], "short leg gross", st(book(np.clip(W, -1, 0), r, f, 0)[1])["cagr"], "| exposure", round(np.abs(W[i:]).sum(1).mean(), 2), "net", round(W[i:].sum(1).mean(), 3), "names a side", round((W[i:] > 1e-4).sum(1).mean()), "turnover a day", round(c[i:].mean() / .0015, 3))
    okp = np.vstack([ok[:1], ok[:-1]]); v = SQ[[f"{c}USDT" for c in coins]].to_numpy("float64")
    x = pd.DataFrame({"y": n, "btc": SC["BTCUSDT"].pct_change().to_numpy(), "alts": pd.DataFrame(np.where(okp, r, np.nan)).mean(axis=1).to_numpy()}, D)
    lr = np.log(s / prev(s))
    for nm, z in {"mom30": roll(lr, 30, "sum", 25), "mom90": roll(lr, 90, "sum", 80), "lowvol": -roll(lr, 30, "std", 25), "size": roll(v, 30, "median", 20), "carry": -roll(f, 14, "mean", 10)}.items():
        x[nm] = book(sleeve(target(z, ok)[0], 21), r, f, 0)[0]
    x = x.loc["2024-01-01":].fillna(0)
    for cols in (["btc", "alts"], [c for c in x if c != "y"]):
        A = np.column_stack([np.ones(len(x)), x[cols]]); b, *_ = np.linalg.lstsq(A, x["y"], rcond=None); Z = A * (x["y"].to_numpy() - A @ b)[:, None]; G0 = Z.T @ Z
        for k in range(1, 22): G = Z[k:].T @ Z[:-k]; G0 += (1 - k / 22) * (G + G.T)
        iA = np.linalg.inv(A.T @ A); se = np.sqrt(np.diag(iA @ G0 @ iA)); print("alpha a year", round(b[0] * 36500, 1), "NW t", round(b[0] / se[0], 2), "betas", dict(zip(cols, b[1:].round(2).tolist())), "t", dict(zip(cols, (b[1:] / se[1:]).round(1).tolist())))
    w = (1 + x["y"]).resample("W").prod() - 1; top = x["y"].nlargest(10).index
    print("weekly t", round(w.mean() / w.std() * len(w) ** .5, 2), "| without best 10 days", st(np.where(D.isin(top), 0, n))["cagr"], "| quarters", {str(a): round(100 * ((1 + v).prod() - 1), 1) for a, v in x["y"].groupby(pd.PeriodIndex(x.index, freq="Q"))})
    with np.errstate(all="ignore"): z = np.abs(np.log(u / q / prev(s)))
    bad = np.isfinite(z) & (z > .22); print("coin days with a wrong implied price", f"{bad.sum() / np.isfinite(z).sum():.2%}"); go("wrong-price coin days dropped", np.where(bad, np.nan, q), np.where(bad, np.nan, u))
    go("spot returns", r=market(coins, "spot")[1])
    for l in (1, 3, 7): go(f"{l} more days of delay", lag=l)
if part == "b":
    go("without Bybit", ex=[e for e in EX if e != "bybit"]); go("Bybit only", ex=["bybit"]); go("first five exchanges", ex=["bitfinex", "bitget", "bybit", "htx", "okx"])
    for j in (.1, .5, 9): go(f"jump filter {j}", jump=j)
    med = pd.DataFrame(SQ[[f"{c}USDT" for c in coins]].to_numpy("float64")).rolling(30, min_periods=20).median().to_numpy()
    for m in (3e6, 5e6, 2e7): go(f"volume over {m / 1e6:.0f}M", ok=ok & (med > m))
    for t in (1, 3, 10, 20, 45): go(f"top {t}", top=t)
    for a in ("2023-01-15", "2023-06-01"): go(f"track record from {a}", start=a)
if part == "shuffle":
    base = st(go("base")[0]); o = []; rng = np.random.default_rng(5); has = np.where(np.isfinite(u).any((0, 1)))[0]
    for k in range(int(sys.argv[2])):
        p = np.arange(len(coins)); p[has] = rng.permutation(has); V = versions(q[:, :, p], u[:, :, p], ok); z = st(chain(V, r, f)[0][0]); o.append((z["cagr"], z["sh"])); print(o[-1], flush=True)
    o = np.array(o, float); print("shuffles", len(o), "median", np.median(o, 0), "as good by Sharpe", int((o[:, 1] >= base["sh"]).sum()), "by return", int((o[:, 0] >= base["cagr"]).sum()))
print(round(time.time() - t0), "s")
