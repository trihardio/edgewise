"""My rebuild of the exchange-drain rule from its description. Import run(); as a script it prints the base case."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; L = H.parent / "onchain/data/cex"
EX = ["bitfinex", "bitget", "bybit", "crypto-com", "gate", "htx", "kucoin", "okx"]
D = pd.date_range("2022-06-01", "2026-12-21"); T = len(D)
STABLE = set("""USDT USDC DAI BUSD TUSD USDP FDUSD USDD USDE PYUSD GUSD FRAX LUSD SUSD EURT EURC EURI USD1 USDS RLUSD USD0 USDY USTC UST AEUR XUSD BFUSD
 CUSD USDX USDG USDF GHO CRVUSD PAX EUR SUSDE USDB USDL PAXG XAUT XAU XAUM KAU BTC WBTC BTCB CBBTC TBTC SOLVBTC LBTC""".split())
rd = lambda n: pd.read_parquet(H / f"data/{n}.parquet")
SC, SQ, PC, FU = rd("spot_close"), rd("spot_qv"), rd("perp_close"), rd("fund")

def perp_of(b): return next((p for p in (f"{b}USDT", f"1000{b}USDT", f"1000000{b}USDT", f"1M{b}USDT") if p in PC), None)

def load():
    q, u = {}, {}
    for e in EX:
        x = pd.read_parquet(L / f"{e}.parquet")
        if "day" not in x: x = x.reset_index()
        x["sym"] = x["sym"].astype(str).str.upper(); x["day"] = pd.to_datetime(x["day"]).dt.normalize().astype("datetime64[ns]")
        ok = {s for s in x["sym"].unique() if s not in STABLE and f"{s}USDT" in SC and perp_of(s)}
        x = x[x["sym"].isin(ok) & (x["day"] >= D[0])]
        g = x.groupby(["day", "sym"], observed=True)[["qty", "usd"]].sum()
        q[e], u[e] = (g[c].unstack().reindex(D) for c in ("qty", "usd"))
    coins = sorted(set().union(*(q[e].columns for e in EX)))
    f = lambda d: np.stack([d[e].reindex(columns=coins).to_numpy("float64") for e in EX])
    return coins, f(q), f(u)

def market(coins, use="perp"):
    s = SC[[f"{c}USDT" for c in coins]].to_numpy("float64"); v = SQ[[f"{c}USDT" for c in coins]].to_numpy("float64")
    p = PC[[perp_of(c) for c in coins]].to_numpy("float64"); f = FU.reindex(columns=[perp_of(c) for c in coins]).to_numpy("float64")
    rs = np.full_like(s, np.nan); rs[1:] = s[1:] / s[:-1] - 1; rp = np.full_like(p, np.nan); rp[1:] = p[1:] / p[:-1] - 1
    r = np.where(np.isfinite(rp), rp, rs) if use == "perp" else rs
    med = pd.DataFrame(v).rolling(30, min_periods=20).median().to_numpy(); cnt = pd.DataFrame(np.isfinite(s)).rolling(60, min_periods=1).sum().to_numpy()
    last = D.get_loc("2026-10-31"); seen = np.isfinite(p) | (np.arange(T)[:, None] > last) & np.isfinite(p[last])   # the perp archive ends there
    ok = (med > 1e6) & (cnt >= 55) & np.isfinite(s) & seen
    return s, np.nan_to_num(r), np.nan_to_num(f), ok

def flows(q, u, jump=.25, floor=3e5):
    bal = np.where((u >= floor) & (q > 0), q, np.nan)
    ch = np.full_like(q, np.nan); ch[:, 1:] = bal[:, 1:] - bal[:, :-1]
    with np.errstate(invalid="ignore"): ch = np.where(np.abs(ch) >= jump * np.concatenate([bal[:, :1], bal[:, :-1]], 1), 0, ch)
    return bal, ch

roll = lambda a, n, how, mp: getattr(pd.DataFrame(a).rolling(n, min_periods=mp), how)().to_numpy()

def scores(q, u, n, jump=.25, minusd=5e5, ex=None):
    """10 score panels: one per exchange, 'sum', 'rank'. High = coins leaving."""
    ex = ex or EX; idx = [EX.index(e) for e in ex]
    bal, ch = flows(q, u, jump); out = {}
    for i in idx:
        s = -roll(ch[i], n, "sum", int(.8 * n)) / roll(bal[i], n, "mean", int(.8 * n))
        out[EX[i]] = np.where(u[i] >= minusd, s, np.nan)
    tb, tc = np.nansum(bal[idx], 0), np.nansum(ch[idx], 0); have = np.isfinite(bal[idx]).any(0)
    s = -roll(np.where(have, tc, np.nan), n, "sum", int(.8 * n)) / roll(np.where(have, tb, np.nan), n, "mean", int(.8 * n))
    out["sum"] = np.where(np.nansum(u[idx], 0) >= minusd, s, np.nan)
    return out

def rank_avg(sc, ok):
    r = [pd.DataFrame(np.where(ok, v, np.nan)).rank(axis=1, pct=True).to_numpy() for k, v in sc.items() if k != "sum"]
    a = np.stack(r); return np.where(np.isfinite(a).any(0), np.where(np.isfinite(a), a, .5).mean(0), np.nan)

def target(s, ok, least=15, frac=3):
    s = np.where(ok, s, np.nan); N = np.isfinite(s).sum(1); r = pd.DataFrame(s).rank(axis=1, method="first").to_numpy()
    k = (N // frac)[:, None]; w = np.where(r > N[:, None] - k, .5, np.where(r <= k, -.5, 0.)) / np.maximum(k, 1)
    w[N < least] = 0; return np.nan_to_num(w), N

def sleeve(w, h): return pd.DataFrame(w).rolling(h, min_periods=1).sum().to_numpy() / h

def book(W, r, f, cost=.0015):
    """W[d] is set at 00:00 of d+1 from data dated d, earns r[d+1]. Returns net daily series on day d+1, and parts."""
    g = np.zeros(T); c = np.zeros(T); fu = np.zeros(T); prev = np.zeros(W.shape[1])
    for d in range(T - 1):
        c[d + 1] = cost * np.abs(W[d] - prev).sum(); g[d + 1] = W[d] @ r[d + 1]; fu[d + 1] = -W[d] @ f[d + 1]
        n = g[d + 1] - c[d + 1] + fu[d + 1]; prev = W[d] * (1 + r[d + 1]) / (1 + n)
    return g - c + fu, g, c, fu

def st(x, a="2024-01-01", b="2026-12-21"):
    x = pd.Series(np.asarray(x), D).loc[a:b]; e = (1 + x).cumprod(); y = len(x) / 365
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sh=round(x.mean() / x.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                yrs=" ".join(f"{k}:{100 * ((1 + v).prod() - 1):+.1f}" for k, v in x.groupby(x.index.year)))

NS, HS = (30, 60, 90), (7, 21, 42)
def versions(q, u, ok, ex=None, jump=.25, minusd=5e5, lag=0):
    V = {}
    for n in NS:
        sc = scores(q, u, n, jump, minusd, ex); sc["rank"] = rank_avg(sc, ok)
        for k, s in sc.items():
            if lag: s = np.vstack([np.full((lag, s.shape[1]), np.nan), s[:-lag]])
            t, N = target(s, ok); V[k, n] = t.astype("float32")
    return V

def chain(V, r, f, cost=.0015, top=5, start="2023-03-01", first="2024-01-01", keys=None):
    """Every 1 Jan and 1 Jul: average weights of the best `top` by Sharpe on all earlier days. Returns series, parts, picks, version returns."""
    keys = keys or [(k, n, h) for k, n in V for h in HS]
    R = {k: book(sleeve(V[k[:2]], k[2]), r, f, cost)[0] for k in keys}; M = np.stack([R[k] for k in keys])
    a = D.get_loc(start); W = np.zeros_like(r); picks = {}
    cuts = [d for d in pd.date_range(first, D[-1], freq="MS") if d.month in (1, 7)] + [D[-1] + pd.Timedelta("1D")]
    for c0, c1 in zip(cuts, cuts[1:]):
        i, j = D.get_loc(c0), D.get_loc(c1) if c1 in D else T
        x = M[:, a:i]; s = x.mean(1) / np.maximum(x.std(1), 1e-9); s[(x != 0).sum(1) < 60] = -9
        best = [keys[k] for k in np.argsort(-s)[:top]]; picks[str(c0.date())] = best
        W[i - 1:j - 1] = np.mean([sleeve(V[k[:2]], k[2])[i - 1:j - 1] for k in best], 0)   # weight set at 00:00 of the first day
    return book(W, r, f, cost), W, picks, R

if __name__ == "__main__":
    coins, q, u = load(); s, r, f, ok = market(coins); print("coins", len(coins), "eligible a day by year", pd.Series(ok.sum(1), D).groupby(D.year).mean().round().to_dict())
    # when was a balance dated d taken? implied price against Binance at 00:00 of d and 24:00 of d
    with np.errstate(all="ignore"):
        for i, e in enumerate(EX):
            p = u[i] / q[i]; big = u[i] > 1e6; o = []
            for lab, ref in (("00:00 of d", np.vstack([s[:1] * np.nan, s[:-1]])), ("24:00 of d", s)):
                z = np.abs(np.log(p / ref)); z = z[big & np.isfinite(z)]; o.append(f"{lab}: med {np.median(z):.4f}")
            z = np.abs(np.log(p / np.vstack([s[:1] * np.nan, s[:-1]]))); z = np.where(big, z, np.nan); m = np.nanmedian(z, 0)
            print(e, o, "price wrong >25%:", [coins[k] for k in np.where(m > .22)[0]][:14])
    V = versions(q, u, ok)
    for h2 in (1, 2):
        (net, g, c, fu), W, picks, R = chain(V, r, f, .0015 * h2)
        i = D.get_loc("2024-01-01"); print(f"cost x{h2}", st(net), "gross", st(g)["cagr"], "cost/yr", round(100 * c[i:].mean() * 365, 1), "fund/yr", round(100 * fu[i:].mean() * 365, 1))
        if h2 == 1: [print(k, v) for k, v in picks.items()]; pd.Series(net, D).loc["2024-01-01":].rename_axis("date").rename("ret").to_csv(H / "data/my_drain.csv"); np.save(H / "data/my_W.npy", W.astype("float32")); base = R
    print("average of all 90, own costs", st(np.mean(list(base.values()), 0)))
    for e in EX + ["sum", "rank"]: print(e, "mean of 9 versions", st(np.mean([base[e, n, h] for n in NS for h in HS], 0)), "| 60/21 from 2023-03", st(base[e, 60, 21], "2023-03-01")["sh"])
    pd.DataFrame({"|".join(map(str, k)): v for k, v in base.items()}, D).astype("float32").to_parquet(H / "data/my_versions.parquet")
