"""Reviewer's own panel: built from raw bars and the lab's words, before reading the lab's code. 4-hour grid x 100 coin slots."""
from pathlib import Path
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
ME = Path(__file__).resolve().parent; RS = ME.parents[1]; ROOT = ME.parents[3]; D = ME / "data"; B = RS / "round16/p2_data/binance"; CA = ROOT / "data/cache/binance_vision"
U = pd.read_csv(RS / "round16/p2_data/universe.csv", low_memory=False); U = U[(U.exchange == "binance") & (U.not_a_coin.astype(str) == "False")].drop_duplicates("symbol")
U = U[[(B / f"1h/{s}.parquet").exists() for s in U.symbol]].reset_index(drop=True)
ix = pd.date_range("2020-01-01", "2026-11-30 23:00", freq="h", tz="UTC"); T = len(ix); N = len(U); g = np.arange(0, T, 4); G = len(g)   # decision at open of bar g, uses bars < g
hod = ix.hour.to_numpy()
O = np.lib.format.open_memmap(D / "O.npy", "w+", np.float32, (N, T)); R = np.lib.format.open_memmap(D / "Rh.npy", "w+", np.float32, (N, T)); F = np.lib.format.open_memmap(D / "Fh.npy", "w+", np.float32, (N, T))
Q = np.zeros((N, T // 24), np.float32); bad = []
for i, r in U.iterrows():
    z = pd.read_parquet(B / f"1h/{r.symbol}.parquet"); a, b = pd.Timestamp(r.first_traded_bar), pd.Timestamp(r.last_traded_bar)
    z = z[(z.index >= a) & (z.index <= b)]; z = z[~z.index.duplicated()].reindex(ix)
    o, c = z.open.to_numpy(float), z.close.to_numpy(float); c = np.where(c > 0, c, np.nan); o = np.where(o > 0, o, np.nan)
    c = pd.Series(c).ffill().to_numpy(); o = np.where(np.isnan(o), np.r_[np.nan, c[:-1]], o)
    nx = np.r_[o[1:], np.nan]; nx = np.where(np.isnan(nx), c, nx); live = (ix >= a) & (ix <= b); nx[np.r_[~live[1:], True]] = c[np.r_[~live[1:], True]]
    ret = np.where(live, nx / o - 1, 0); R[i] = np.nan_to_num(ret); O[i] = np.where(live & z.open.notna().to_numpy(), o, np.nan)
    f = B / f"funding/{r.symbol}.parquet"; fr = np.zeros(T)
    if f.exists():
        q = pd.read_parquet(f).rate; p = ((q.index.round("h") - ix[0]) / pd.Timedelta("1h")).astype(int); k = (p >= 0) & (p < T); np.add.at(fr, p[k], q.to_numpy()[k])
    F[i] = fr; qv = np.nan_to_num(z.quote_volume.to_numpy()); Q[i] = qv.reshape(-1, 24).sum(1)
    if np.nanmax(np.abs(ret)) > 1.5: bad.append((r.symbol, str(ix[np.nanargmax(np.abs(ret))]), round(float(np.nanmax(np.abs(ret))), 2)))
print(N, "coins; hour moves over 150%:", bad[:12])
qd = pd.DataFrame(Q.T); has = (qd > 0).cumsum(); med = qd.rolling(30, min_periods=30).median().where((qd > 0).rolling(30).sum() >= 30).shift(1).to_numpy()   # through yesterday
S = np.full((G, 100), -1, np.int16)
for d in range(T // 24):
    m = np.nan_to_num(med[d]); k = np.argsort(-m, kind="stable")[:100]; k = k[m[k] >= 2e6]; S[d * 6:d * 6 + 6, :len(k)] = np.sort(k)
np.save(D / "S.npy", S); np.save(D / "syms.npy", U.symbol.to_numpy().astype(str)); print("coins a day by year", [int((S[(ix[g].year == y)] >= 0).sum(1).mean()) for y in range(2020, 2027)])
# market: equal mean of the day's list
mk = np.zeros(T)
for d in range(T // 24):
    k = S[d * 6]; k = k[k >= 0]
    if len(k): mk[d * 24:d * 24 + 24] = R[k, d * 24:d * 24 + 24].mean(0)
np.save(D / "mk.npy", mk); ms = pd.Series(mk); msd = ms.rolling(720, min_periods=200).std().shift(1).to_numpy(); jump = np.where(np.abs(mk) > 3 * msd, np.sign(mk), 0)
def rs(x, n): return pd.Series(x).rolling(n, min_periods=max(1, n // 2)).sum().to_numpy()
def rm(x, n): return pd.Series(x).rolling(n, min_periods=max(1, n // 2)).mean().to_numpy()
def at(x): return np.r_[np.full(1, np.nan), x[g[1:] - 1]].astype(np.float32)   # last finished bar
names = None; X = {}; inv = {i: (np.nonzero(S == i)) for i in range(N)}
VOL = np.full((G, 100), np.nan, np.float32)
for i in range(N):
    t, j = inv[i]
    if not len(t): continue
    s = U.symbol[i]; z = pd.read_parquet(B / f"1h/{s}.parquet", columns=["high", "low", "close", "quote_volume", "taker"]); z = z[~z.index.duplicated()].reindex(ix)
    l = np.log1p(R[i].astype(float)); live = z.close.notna().to_numpy(); l0 = np.where(live, l, np.nan); q = z.quote_volume.where(z.quote_volume > 0).to_numpy(); tk = np.where(np.isnan(q), np.nan, z.taker.to_numpy()); tq = tk * q
    v30 = np.sqrt(rm(l0 ** 2, 720)); up = l > 0; ses = [(hod < 8), (hod >= 8) & (hod < 14), (hod >= 14)]; f = {}
    for n in (4, 24, 72, 168, 720): f[f"r{n}"] = rs(l0, n) / v30
    for n in (4, 24, 72, 168, 720): f[f"tk{n}"] = rs(tq, n) / rs(np.where(np.isnan(tk), np.nan, q), n)
    f["tkup"] = rs(np.where(up, tq, 0), 168) / rs(np.where(up, q, 0), 168); f["tkdn"] = rs(np.where(~up, tq, 0), 168) / rs(np.where(~up, q, 0), 168)
    for k, m in zip(("as", "eu", "us"), ses): f["tk" + k] = rs(np.where(m, tq, 0), 168) / rs(np.where(m, q, 0), 168); f["r" + k] = rs(np.where(m, l, 0), 168) / v30
    f["tkch"] = f["tk24"] - f["tk720"]; f["v24"] = np.sqrt(rm(l0 ** 2, 24)) / v30; f["v30"] = v30; f["q1"] = np.log(rm(q, 24) / rm(q, 720)); f["q7"] = np.log(rm(q, 168) / rm(q, 720)); f["q30"] = np.log(rm(q, 720))
    f["ami"] = np.log(rm(np.abs(l0), 168) / rm(q, 168)); hi, lo = z.high.rolling(720, min_periods=200).max().to_numpy(), z.low.rolling(720, min_periods=200).min().to_numpy(); c = z.close.to_numpy(); f["pos"] = (c - lo) / (hi - lo); f["max"] = pd.Series(l0).rolling(168, min_periods=80).max().to_numpy() / v30
    # same coming four clock hours on earlier days
    r4 = rs(l0, 4); t4 = rm(tk, 4)
    for n in (7, 30): f[f"ch{n}"] = sum(np.roll(r4, 24 * k - 4) for k in range(1, n + 1)) / v30 / n; f[f"ct{n}"] = sum(np.roll(t4, 24 * k - 4) for k in range(1, n + 1)) / n
    fr = F[i].astype(float)
    for n in (24, 168, 720): f[f"f{n}"] = rs(fr, n)
    p = CA / f"premium_1h/{s}.parquet"
    if p.exists(): a = pd.read_parquet(p, columns=["p_close"]).p_close; pr = a[~a.index.duplicated()].reindex(ix).to_numpy()
    else: pr = np.full(T, np.nan)
    f["p1"] = pr; f["p24"] = rm(pr, 24); f["p168"] = rm(pr, 168); f["pch"] = f["p24"] - f["p168"]
    p = next((p for n in (s, s.replace("1000000", "", 1), s.replace("1000", "", 1)) if (p := CA / f"spot_1h/{n}.parquet").exists()), None)
    if p is not None: a = pd.read_parquet(p, columns=["quote_volume", "trades"]); a = a[~a.index.duplicated()].reindex(ix); sq = a.quote_volume.to_numpy(); f["sp"] = np.log(rs(sq, 168) / rs(q, 168)); f["ts"] = np.log(rs(sq, 24) / rs(a.trades.to_numpy(), 24)) - np.log(rs(sq, 720) / rs(a.trades.to_numpy(), 720))
    else: f["sp"] = f["ts"] = np.full(T, np.nan)
    e = l - mk; f["mj"] = rs(np.where(np.roll(jump, 1) != 0, np.roll(jump, 1) * e, 0), 720) / v30   # hour after a market jump, relative
    big = np.where(np.abs(l0) > 4 * np.r_[np.nan, v30[:-1]], np.sign(l), 0); idx = pd.Series(np.where(big != 0, np.arange(T), np.nan)).ffill().to_numpy(); f["lj"] = np.where(np.isnan(idx), 0, big[np.nan_to_num(idx).astype(int)]) * np.exp(-(np.arange(T) - np.nan_to_num(idx)) / 72)
    if names is None: names = list(f); X = {k: np.full((G, 100), np.nan, np.float32) for k in names}
    for k in names:
        y = at(np.where(np.isfinite(f[k]), f[k], np.nan)); X[k][t, j] = y[t]
    VOL[t, j] = at(v30)[t]
# cross-section ranks in -1..1, missing = 0
Z = np.zeros((len(names), G, 100), np.float32); ok = S >= 0
for n, k in enumerate(names):
    x = X[k]; x = np.where(ok, x, np.nan); m = np.isfinite(x); o = np.argsort(np.argsort(np.where(m, x, np.inf), 1), 1); c = m.sum(1, keepdims=True); Z[n] = np.where(m & (c > 5), 2 * (o + .5) / np.maximum(c, 1) - 1, 0)
np.save(D / "Z.npy", Z); np.save(D / "VOL.npy", VOL); np.save(D / "names.npy", np.array(names))
# states, each a rank against its own past 180 days, 0..1
M = pd.DataFrame({"mv": ms.rolling(168).std(), "mr1": ms.rolling(24).sum(), "mr7": ms.rolling(168).sum(), "mr30": ms.rolling(720).sum(), "mj": pd.Series(np.abs(jump)).ewm(halflife=48).mean()}).shift(1).iloc[g].reset_index(drop=True)
bt = pd.Series(np.log1p(R[int(np.where(U.symbol == "BTCUSDT")[0][0])].astype(float))); M["b7"] = bt.rolling(168).sum().shift(1).iloc[g].to_numpy(); M["bv"] = bt.rolling(168).std().shift(1).iloc[g].to_numpy()
M["disp"] = np.nanstd(X["r168"] * VOL, 1); M["brd"] = np.nanmean(X["r168"] > 0, 1); M["fm"] = np.nanmean(X["f168"], 1); M["tm"] = np.nanmean(X["tk24"], 1); M["pm"] = np.nanmean(X["p24"], 1)
M = M.rolling(1080, min_periods=300).rank(pct=True).fillna(.5); M["us"] = (ix[g].hour >= 12).astype(float); M["we"] = (ix[g].weekday >= 5).astype(float)
np.save(D / "M.npy", M.to_numpy(np.float32)); print(len(names), "facts", M.shape[1], "states"); print({k: round(float(np.isfinite(X[k][ok]).mean()), 2) for k in names if np.isfinite(X[k][ok]).mean() < .97})
