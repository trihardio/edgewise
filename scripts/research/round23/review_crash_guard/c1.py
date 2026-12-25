"""Crash losses of the two coin books, my own reading. Flow = the round 19 reviewer's targets scaled to 15% volatility with the list of round 22 applied; Lean = both accounts in one.
Prices: daily bars of round 17 (not the lab's download) and, for the path inside the day, the raw 1-minute Binance bars on disk. Per dollar of crypto money at 1x: Flow .56, Lean .44 (January 2027 weights)."""
import numpy as np, pandas as pd, pyarrow.parquet as pq
B = "scripts/research/"; D = B + "round22/review_coin_books_2/data/"
z = np.load(D + "panel.npz"); days = pd.DatetimeIndex(z["days"]); C = [str(c) for c in z["coins"]]; w = np.load(D + "w.npz"); bad = w["bad"]
def ban(W):
    a = np.maximum(W, 0); k = np.where(bad, 0, a); s, t = k.sum(1), a.sum(1); return k * np.minimum(np.where(s > 0, t / np.maximum(s, 1e-12), 1), 2)[:, None] + np.minimum(W, 0)
F0 = pd.read_parquet(B + "round23/review_costs_crypto/data/flow_scaled.parquet"); extra = [c for c in F0 if c not in C]
F = ban(F0.reindex(index=days, columns=C).fillna(0).to_numpy(float)); L = (ban(w["BG"].astype(float)) + ban(w["Gx"].astype(float))) / 2; uf, ul = .56, .44
S = pd.DataFrame(uf * F, days, C); Q = pd.DataFrame(ul * L, days, C); N = S + Q; act = (np.abs(F).sum(1) > 0) & (np.abs(L).sum(1) > 0)
r = N.abs().sum(axis=1) / (S.abs().sum(axis=1) + Q.abs().sum(axis=1)); g = r[act].groupby(r[act].index.year)
print("gross 1x flow/lean/net", {y: tuple(round(float(x[act].loc[str(y)].abs().sum(1).mean()), 2) for x in (S, Q, N)) for y in (2024, 2025, 2026)}); print("netted / added up by year", g.mean().round(3).to_dict(), "| flow weight left out (coins the panel lacks) since 2024", round(float(F0.loc["2024":, extra].abs().sum(1).mean() / F0.loc["2024":].abs().sum(1).mean()), 3))
P = B + "round17/data/"; have = set(pq.ParquetFile(P + "open.parquet").schema.names); cols = ["binance:" + x for x in C if "binance:" + x in have]
o, h, l, c = (pd.read_parquet(P + f"{k}.parquet", columns=cols).rename(columns=lambda s: s.split(":")[1]) for k in ("open", "high", "low", "close"))
o, h, l, c = (x.set_axis(pd.DatetimeIndex(x.index).tz_localize(None)) for x in (o, h, l, c))
up, dn, cl = h / o - 1, l / o - 1, c / o - 1
def worst(W, d):
    v = W.loc[d]; v = v[v.abs() > 1e-9]; u, x, e = up.loc[d].reindex(v.index), dn.loc[d].reindex(v.index), cl.loc[d].reindex(v.index); ok = u.notna(); f = v.abs().sum() / v[ok].abs().sum(); v, u, x, e = v[ok], u[ok], x[ok], e[ok]
    return -(v.clip(lower=0) @ x + v.clip(upper=0) @ u) * f, -(v.clip(lower=0) @ x) * f, (v @ e) * f, 1 / f
d = pd.Timestamp("2025-10-10"); print("10 Oct 2025, 1x:", {n: tuple(round(100 * float(k), 1) for k in worst(X, d)) for n, X in (("flow part", S), ("lean part", Q), ("netted", N))}, "(worst prices at once, longs alone at the low, close, % priced)")
T = {k: (worst(S, k)[0] + worst(Q, k)[0], worst(N, k)[0], worst(N, k)[1], worst(N, k)[2]) for k in days[act] if k in up.index and k >= pd.Timestamp("2024-07-01")}
T = pd.DataFrame(T, index=["added", "net", "longs", "close"]).T; print("ten worst days since July 2024 (added up, netted, longs only at the low, close) % at 1x\n", (100 * T.nlargest(10, "added")).round(1).to_string()); print("ratio netted / added on the 30 worst days", round(float((T.net / T.added)[T.added.nlargest(30).index].mean()), 3))
W0 = N.loc[d]; res = []
for k in days[(days >= "2025-07-01") & (days < "2026-02-01")]: v = N.loc[k]; v = v[v.abs() > 1e-9]; u, x = up.loc[d].reindex(v.index), dn.loc[d].reindex(v.index); m = u.notna(); q = v.abs().sum() / v[m].abs().sum(); res.append((-(v[m].clip(lower=0) @ x[m] + v[m].clip(upper=0) @ u[m]) * q, -(v[m].clip(lower=0) @ x[m]) * q))
a = 100 * np.array(res); print("10 Oct prices put on every day's netted book, July 2025 to January 2026:", len(a), "days, worst prices mean/min/max", a[:, 0].mean().round(1), a[:, 0].min().round(1), a[:, 0].max().round(1), "| longs only at the low, shorts gone at entry price", a[:, 1].mean().round(1), a[:, 1].max().round(1))
m = np.load(B + "round23/crash_guard/data/m1/2025-10-10_klines.npz"); nm = [str(s) for s in m["names"]]; A = m["A"].astype(float); v = W0.reindex(nm).fillna(0).to_numpy(); print("minute file", A.shape, "priced", round(float(np.abs(v).sum() / W0.abs().sum()), 3))
ok = np.isfinite(A[0, :, 0]); O = np.where(ok, A[0, :, 0], np.nan); H, Lo, Cl = (pd.DataFrame(A[:, :, i]).ffill().to_numpy() / O - 1 for i in (1, 2, 3)); v = np.where(np.isfinite(Cl).all(0), v, 0); i = [nm.index(k) for k in ("BTCUSDT", "ETHUSDT") if k in nm]
print("minute bars against daily bars, biggest gap in the day's low and high", [round(float(np.nanmax(np.abs((q - z.loc[d].reindex(nm).to_numpy())))), 4) for q, z in ((np.nanmin(Lo, 0), dn), (np.nanmax(H, 0), up))])
Cl, H, Lo = (np.nan_to_num(x) for x in (Cl, H, Lo)); cp, wp = Cl @ v, Lo @ np.maximum(v, 0) + H @ np.minimum(v, 0); lng = Cl @ np.maximum(v, 0); lw = Lo @ np.maximum(v, 0); sh = Cl @ np.minimum(v, 0); t = int(np.argmin(lng)); f = lambda x: round(100 * float(x), 1)
print("path at 1x: lowest minute close", f(cp.min()), "| same minute lows and highs", f(wp.min()), "| close", f(cp[-1]))
best = min((sh[k] + lw[k:].min(), k) for k in range(1440)); print("all shorts taken at minute k, longs kept: worst mark over k and later", f(best[0]), "k", best[1], "| if the shorts go at their own worst gain", f((H @ np.minimum(v, 0)).min() + lw.min()), "| end of day after losing shorts at the worst minute", f(min(sh[k] + lng[-1] for k in range(1440))))
