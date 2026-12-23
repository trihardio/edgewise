"""Gas tightness (EIA storage against the season and the weather, known each Thursday) and shares of gas producers. US names, the FCG fund (its holdings of the day, dead names included), and Canadian producers, which nobody looked at before."""
import sys, numpy as np, pandas as pd, base as B, net
b = B.book(["GAS_US"], "2000"); days = b.z.index; F = pd.read_parquet(net.D / "f_ng.parquet").reindex(days); K = B.K
z = lambda f: (f / f.abs().rolling(500, min_periods=120).mean()).clip(-2, 2); ST = [k for k in F if "storage" in k or "tightness" in k]; Z = pd.DataFrame({k: z(F[k]) for k in F}); ok0 = Z["tightness 8w"].notna(); SG = {"mean of 9": Z[ST].mean(axis=1), **{k: Z[k] for k in ST}, **{k: Z[k] for k in F if "demand" in k}}; SG = {k: v.where(ok0) for k, v in SG.items()}
yv = pd.read_parquet(net.D / "yf.parquet"); C = yv[[c for c in yv if c.endswith("|Close")]]; C.columns = [c[:-6] for c in C]; r = C.reindex(C.index.union(days)).ffill(limit=3).reindex(days).pct_change(fill_method=None).clip(-.5, .5)
grp = lambda T, k=2: (lambda x: x.mean(axis=1).where(x.notna().sum(axis=1) >= k))(r[[t for t in T if t in r]])
BK = dict(US=(grp(["EQT", "AR", "RRC", "CTRA", "CNX", "EXE", "SWN"], 3), "SPY"), FCG=(r.FCG, "SPY"), CANADA=(grp(["TOU.TO", "ARX.TO", "BIR.TO", "PEY.TO", "AAV.TO", "POU.TO", "NVA.TO"], 3), "XIC.TO"), PIPES=(grp(["KMI", "WMB", "OKE", "TRGP"]), "SPY"), COAL=(grp(["BTU", "ARCH", "AMR", "HCC", "ARLP"]), "SPY"), USERS=(grp(["CF", "LYB", "OLN", "WLK", "NTR"]), "SPY"), OILCO=(r.XOP, "SPY"), UTIL=(r.XLU, "SPY"))
def beta(a, m): return (a.rolling(250, min_periods=120).cov(m) / m.rolling(250, min_periods=120).var()).shift(1).clip(0, 3)
def trade(f, bk, tgt=.20, cap=1.0, hedge=True, lag=2, k=None, every=5, longonly=False):
    """Weight known at close t, reset once a week (Thursday close decides, Friday close fills), 0.05% a side per leg plus 0.03% slippage, 1% borrow on the short leg."""
    k = K if k is None else k; a, h = BK[bk]; m = r[h] if h in r else r.SPY; be = beta(a, m) if hedge else a * 0; x = a - be * m; vol = x.ewm(span=60, min_periods=40).std() * np.sqrt(252); w = (f * tgt / vol).clip(-cap, cap)
    if longonly: w = w.clip(lower=0)
    w = w.where(days.dayofweek == 3).ffill(limit=6).shift(lag - 1).fillna(0) if every == 5 else w.shift(lag).fillna(0)
    w = w.shift(0); ht = w * be.fillna(0); return (w * a.fillna(0) - ht * m.fillna(0) - k * .0008 * (w.diff().abs() + ht.diff().abs()) - .01 * (w.clip(upper=0).abs() + ht.clip(lower=0)) / 252)["2012-08-13":], w
def st(y): e = (1 + y).cumprod(); return [100 * (e.iloc[-1] ** (252 / len(y)) - 1), y.std() * 1587, B.sr(y), B.sr(y[:"2015"]), B.sr(y["2016":"2020"]), B.sr(y["2021":]), 100 * (e / e.cummax() - 1).min()]
if __name__ == "__main__":
    print("days with prices by year", {k: v[0].notna().groupby(days.year).sum().loc[[2008, 2013, 2020, 2026]].to_dict() for k, v in BK.items()}); rows = []; Y = {}
    for bk in BK:
        for s, f in SG.items():
            y, w = trade(f, bk); Y[bk, s] = y; B.log("gas_shares", f"{bk} {s}", y)
            if s in ("mean of 9", "tightness 8w", "storage below norm"): rows.append([bk, s, *st(y), w.abs().mean()])
    print(pd.DataFrame(rows, columns="basket signal CAGR vol SR to15 16-20 21-26 DD notional".split()).round(2).to_string(index=False)); T = pd.DataFrame({bk: {s: B.sr(Y[bk, s]) for s in SG} for bk in BK}); print(T.round(2).to_string())
    f = SG["mean of 9"]; rng = np.random.default_rng(1)
    for bk in ("US", "FCG", "CANADA"):
        g = B.sr(Y[bk, "mean of 9"]); q = f.dropna(); sh = [B.sr(trade(pd.Series(np.roll(q.to_numpy(), n), q.index).reindex(days), bk)[0]) for n in rng.integers(250, len(q) - 250, 250)]
        nh, _ = trade(f, bk, hedge=False); lo, _ = trade(f, bk, longonly=True); bh, _ = trade(f * 0 + 1, bk); print(bk, "shifted signal: real", round(g, 2), "median", round(np.median(sh), 2), "95%", round(np.percentile(sh, 95), 2), "share above", round(np.mean(np.array(sh) >= g), 3), "| no hedge", round(B.sr(nh), 2), "| long side only", round(B.sr(lo), 2), "| always long, hedged", round(B.sr(bh), 2), "| later by 1w 2w 4w 8w", [round(B.sr(trade(f.shift(n), bk)[0]), 2) for n in (5, 10, 20, 40)], "| 2x", round(B.sr(trade(f, bk, k=2)[0]), 2))
        y = Y[bk, "mean of 9"]; print("   by year %", (100 * ((1 + y).groupby(y.index.year).prod() - 1)).round(0).astype(int).to_dict())
    print(pd.DataFrame({bk: Y[bk, "mean of 9"] for bk in BK}).corr().round(2).to_string())
