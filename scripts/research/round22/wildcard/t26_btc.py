"""The Bitcoin filter (skip a move that Bitcoin explains by more than 20%), found on Binance, tried unchanged on Hyperliquid and MEXC. Also: trade the part Bitcoin does not explain."""
from t20_fresh import *
bt = pd.read_parquet(W / "btc_1h.parquet"); BT = pd.Series(bt.o.values, pd.to_datetime(bt.t, unit="ms"))
def run2(O, v, off, hr, lo, mode, thr=.01, step=24):
    a, s, e, x = off; o = []; B = BT.reindex(O.index).ffill(); k_ = 24 // step if step < 24 else 1; per = O.index.hour == hr; lO, lB = np.log(O[per]).diff(), np.log(B[per]).diff()
    for f in O.index[(O.index.dayofweek == 4) & (O.index.hour == hr)]:
        if f + x * H > O.index[-1] or f < pd.Timestamp("2026-01-28"): continue
        m = O.loc[f + s * H] / O.loc[f] - 1; g = O.loc[f + x * H] / O.loc[f + e * H] - 1; k = (v.loc[f] > lo) & m.notna() & g.notna(); m, g = m[k], g[k]
        if len(m) < 8: continue
        p = lO.loc[f - pd.Timedelta(days=60):f, m.index]; q = lB.loc[p.index]; n = p.notna().sum(); be = p.sub(p.mean()).mul(q - q.mean(), axis=0).mean() / q.var(); be = be.where(n > 12, 0).fillna(0); bm = float(B.loc[f + s * H] / B.loc[f] - 1); d = m - m.median()
        if mode == "resid": d = (m - be * bm); d = d - d.median()
        z = d.abs() > thr
        if mode == "skip": z &= (be * bm * np.sign(d) / d.abs().clip(lower=1e-6)) <= .2
        if z.sum() < 2: o.append((f, np.nan, 0)); continue
        o.append((f, (-np.sign(d) * g)[z].mean() - 2e-3, z.sum()))
    return pd.DataFrame(o, columns=["f", "r", "n"]).set_index("f")
P, Q = {}, {}
for f in sorted((W / "mexc").glob("*.parquet")):
    if f.stem in US: x = pd.read_parquet(f).sort_values("time"); x.index = pd.to_datetime(x.time, unit="s"); P[f.stem] = fix(x.open.astype(float), x.close.astype(float)); Q[f.stem] = x.amount.astype(float)
M_ = pd.DataFrame(P).loc[:"2026-12-23"].asfreq("h"), pd.DataFrame(Q).loc[:"2026-12-23"].asfreq("h"); P, Q = {}, {}
for f in sorted((W / "hl4").glob("*.parquet")):
    if f.stem.split("_", 1)[-1] in US: x = pd.read_parquet(f); x.index = pd.to_datetime(x.t, unit="ms"); P[f.stem] = fix(x.o, x.c); Q[f.stem] = x.v * x.c
L_ = pd.DataFrame(P).asfreq("4h"), pd.DataFrame(Q).asfreq("4h"); O, V, _ = load(); O, V = O.asfreq("h"), V.asfreq("h")
for lab, O_, v_, off, hr, lo in (("Binance", O, V.fillna(0).rolling(336, min_periods=72).mean() * 24, (0, 46, 47, 54), 21, 1e6), ("MEXC $200k+", M_[0], M_[1].fillna(0).rolling(336, min_periods=72).mean() * 24, (0, 46, 47, 54), 21, 2e5), ("Hyperliquid $200k+", L_[0], L_[1].fillna(0).rolling(84, min_periods=18).mean() * 6, (0, 44, 48, 56), 20, 2e5)):
    R = {m: run2(O_, v_, off, hr, lo, m) for m in ("plain", "skip", "resid")}; b = R["plain"].r
    for m, z in R.items(): d = (z.r - b).dropna(); print(f"{lab} {m}: weekends {z.r.notna().sum()} names {z.n.mean():.0f} mean after 20bp round trip {z.r.mean()*1e4:+.0f}bp t {t(z.r.dropna()):.1f} won {(z.r.dropna()>0).mean():.0%}" + ("" if m == "plain" else f" | difference {d.mean()*1e4:+.0f}bp t {t(d):.1f}"), flush=True)
