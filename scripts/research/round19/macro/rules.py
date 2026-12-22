"""Every forecast family. Positive = long. All causal: only rolling or shifted operations."""
import numpy as np, pandas as pd
import lib as L

def build(b):
    R = {}
    c, v, z = b.cum, b.vol, b.z
    for f in (2, 4, 8, 16, 32, 64):
        R[f"ewmac{f}"] = (c.ewm(span=f, min_periods=f).mean() - c.ewm(span=4 * f, min_periods=4 * f).mean()) / v / np.sqrt(f)
    for n in (10, 20, 40, 80, 160, 320):
        hi, lo = c.rolling(n, min_periods=n // 2).max(), c.rolling(n, min_periods=n // 2).min()
        R[f"brk{n}"] = ((c - (hi + lo) / 2) / (hi - lo).where(hi > lo)).ewm(span=max(n // 4, 1)).mean()
    for n in (21, 63, 126, 252): R[f"tsm{n}"] = np.sign(z.rolling(n, min_periods=n // 2).sum())
    k = (b.p["carry"].ffill(limit=10) / v / 16)
    for n in (5, 20, 60, 125): R[f"carry{n}"] = k.ewm(span=n, min_periods=min(n, 20)).mean().where(b.px.notna()).clip(-5, 5)
    def dem(f): return f - f.T.groupby(b.cls).transform("median").T
    R["relcarry"] = dem(R["carry60"])
    # yearly carry strips the harvest season out of commodity curves
    R["carryyr"] = k.rolling(252, min_periods=200).mean().clip(-5, 5)
    for n in (40, 126, 252): R[f"xsmom{n}"] = dem(z.rolling(n, min_periods=n // 2).mean())
    R["value5y"] = -dem(z.rolling(1260, min_periods=900).mean())
    R["rev1w"] = -z.rolling(5).mean()
    R["xsrev1w"] = -dem(z.rolling(5).mean())
    R["xsrev1m"] = -dem(z.rolling(21).mean())
    for n in (125, 250): R[f"skew{n}"] = -z.rolling(n, min_periods=n // 2).skew()
    R["relskew"] = dem(R["skew250"])
    acc = R["ewmac16"]; R["accel16"] = acc - acc.shift(16); acc = R["ewmac32"]; R["accel32"] = acc - acc.shift(32)
    # asset-class trend: trend of the equal-risk class index
    ci = z.T.groupby(b.cls).mean().T.fillna(0).cumsum()
    for f in (8, 32):
        g = (ci.ewm(span=f).mean() - ci.ewm(span=4 * f).mean()) / ci.diff().rolling(250, min_periods=60).std()
        R[f"clstrend{f}"] = pd.DataFrame({i: g[b.cls[i]] for i in z}).where(b.px.notna())
    # seasonality: average return in the coming month in past years (Keloharju, Linnainmaa, Nyberg)
    mz = z.groupby([z.index.year, z.index.month]).sum(min_count=10)
    S = {}
    ym = [(y, m) for y, m in mz.index]
    for mth in range(1, 13):
        x = mz.xs(mth, level=1); S[mth] = x.shift(1).rolling(10, min_periods=5).mean()
    # month of the day the position earns: two days ahead, calendar known in advance
    fut = pd.Series(z.index, z.index).shift(-2); fut = fut.fillna(pd.Series(z.index + 2 * pd.offsets.BDay(), z.index))
    sea = pd.DataFrame([S[d.month].loc[d.year].to_numpy() if d.year in S[d.month].index else np.full(z.shape[1], np.nan) for d in fut], z.index, z.columns)
    R["season"] = sea.where(b.px.notna()); R["relseason"] = dem(R["season"])
    # low-vol regime conditioning, long-only, vol-timed long
    R["long"] = z.where(b.px.notna()) * 0 + 1
    vr = (v / v.rolling(2520, min_periods=500).mean())
    R["trend_lowvol"] = R["ewmac16"] * (2 - 1.5 * vr.rank(axis=1, pct=True).where(vr.notna()))
    return R
