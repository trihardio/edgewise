"""Part 2a map: a sweep confirmed by an open-interest drop (forced closing), BTC and ETH, 1m bars and 5-minute open interest, design only.
5-minute bar trades beyond the low (high) of the previous 24h / 72h and closes back inside; open interest over the 15 minutes to that
close (row stamped at the close, used 5 minutes later) falls by x or more. Buy (sell) at the first 1m open after the OI row is usable."""
import numpy as np
import pandas as pd
import events as V
CUT = pd.Timestamp("2024-01-01", tz="UTC"); rows = []; rng = np.random.default_rng(4)
for s, a in (("BTCUSDT", "2020-09-01"), ("ETHUSDT", "2021-12-01")):
    m = pd.read_parquet(V.ROOT / f"data/cache/round13_crypto/perp_1m/{s}.parquet", columns=["open", "high", "low", "close"]); m = m[(m.index >= a) & (m.index < CUT)]
    if s == "BTCUSDT": oi = pd.read_parquet(V.ROOT / "data/cache/binance_vision/hourly/metrics_BTCUSDT.parquet").oi
    else: oi = pd.read_parquet(V.ROOT / "scripts/research/round15/w1_majors_micro/data/metrics_ETHUSDT.parquet").oi
    oi = oi[oi.index < CUT]; oi = oi.where(oi > 0)
    b = m.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    end = b.index + pd.Timedelta(minutes=5); o1 = oi.reindex(end).to_numpy(); o0 = oi.reindex(end - pd.Timedelta(minutes=15)).to_numpy(); d = o1 / o0 - 1
    d = np.where(np.abs(d) > .15, np.nan, d)                                   # archive faults (round 15 PREREG)
    ent = m.open.reindex(end + pd.Timedelta(minutes=5)).to_numpy()
    fw = {h: m.open.reindex(end + pd.Timedelta(minutes=5 + 60 * h)).to_numpy() / ent - 1 for h in (1, 4, 24)}
    for n in (24, 72):
        lo, hi = b.low.rolling(n * 12).min().shift(1), b.high.rolling(n * 12).max().shift(1)
        for side, sw in ((1, (b.low < lo) & (b.close > lo)), (-1, (b.high > hi) & (b.close < hi))):
            for nm, c in (("any", np.isfinite(d)), ("OI -0.5%", d <= -.005), ("OI -1%", d <= -.01), ("OI not down", d >= 0)):
                e = V.dedupe((sw.to_numpy() & c), 48)
                for h, f in fw.items():
                    v = side * f[e]; ok = np.isfinite(v); v = v[ok]; q = b.index[e][ok].quarter % 2 == 1
                    if len(v) < 8: continue
                    base = side * np.nanmean(f)
                    rows.append((s[:3], "low" if side > 0 else "high", n, nm, h, len(v), v.mean() * 1e4, base * 1e4, v.mean() / v.std() * len(v) ** .5, v[q].mean() * 1e4, v[~q].mean() * 1e4))
r = pd.DataFrame(rows, columns="coin swept window_h oi hold_h n gross_bp usual_bp t odd_bp even_bp".split()); r.to_csv(V.H / "out/map_sweep_oi.csv", index=False)
print("round trip 14 bp normal, 18 bp in a shock"); print(r[(r.oi != "any") & (r.hold_h != 1)].round(1).to_string(index=False))
