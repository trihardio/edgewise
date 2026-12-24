"""Part 2, trades on the gap between Binance and Bybit. Minute bars around 130 market-wide cascades (data/m1) and all coin-days whose daily low or high was over 2% apart (data/idio).
T: gap at the minute's close over `th` -> both legs at the next minute's open, out when it is under a quarter of it or after `hold` minutes.
M: resting order on one venue at the other venue's last close +- d, hedged at the other venue's next minute open, same exit.
W: who gets filled: one bid at the price of 15 minutes ago less d on each venue, what the coin does afterwards."""
from pathlib import Path
import sys
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"
FEE = dict(a=5e-4, b=5.5e-4); MK = dict(a=2e-4, b=2e-4)


def fix(x):
    r = np.nanmedian(x.ac / x.bc)
    if abs(r - 1) > .5: x[["bo", "bh", "bl", "bc"]] *= 10 ** np.round(np.log10(r))
    return x


def exitat(g, i, sgn, lv, hold):
    """First minute after i whose close gap is back under lv (in the direction traded), else i + hold, else the last minute but one."""
    e = min(i + hold, len(g) - 2); z = np.flatnonzero(sgn * g[i:e] < lv); return i + int(z[0]) if len(z) else e


def sim(x, key, src, T, M, W):
    t = x.t.to_numpy(); n = len(t); A = {k: x["a" + k].to_numpy(float) for k in "ohlc"}; B = {k: x["b" + k].to_numpy(float) for k in "ohlc"}
    if n < 100 or not (np.min(A["l"]) > 0 and np.min(B["l"]) > 0): return
    g0 = np.log(A["c"] / B["c"]); base = pd.Series(g0).shift(3).rolling(60, min_periods=15).median().to_numpy(); g = g0 - base
    for th, fl in [(a, f) for a in (.005, .01, .02, .03, .05) for f in "oc"]:                                         # fl: filled at the next minute's open, or at its close
        i = 16
        while i < n - 3:
            if not abs(g[i]) > th: i += 1; continue
            s = np.sign(g[i]); j = i + 1; k = exitat(g0 - base[i], j, s, th / 4, 120) + 1                              # sell the dear one, buy the cheap one
            pn = s * ((B[fl][k] / B[fl][j] - 1) - (A[fl][k] / A[fl][j] - 1)); T.append((src, key, t[j], th, fl, s, pn, k - j, g[i])); i = k + 1
    for d in (.01, .02, .03, .05):
        for v, X, Y, bb in (("a", A, B, base), ("b", B, A, -base)):
            for s in (1, -1):                                                                                          # 1 = resting buy under, -1 = resting sell over
                i = 16
                while i < n - 3:
                    p = Y["c"][i - 1] * np.exp(bb[i - 1]) * (1 - s * d)
                    hit = X["l"][i] < p * .999 if s == 1 else X["h"][i] > p * 1.001
                    if not hit: i += 1; continue
                    j = i + 1; hedge = Y["c"][j]; gg = s * -(np.log(X["c"] / Y["c"]) - bb[i - 1]); z = np.flatnonzero(gg[i:min(i + 60, n - 2)] < d / 4); k = (i + int(z[0]) if len(z) else min(i + 60, n - 2)) + 1
                    k = max(k, j); pn = s * ((X["c"][k] / p - 1) - (Y["c"][k] / hedge - 1)); alone = s * (X["o"][min(i + 60, n - 1)] / p - 1); M.append((src, key, t[i], v, d, s, pn, k - i, alone)); i = k + 1
    for d in (.03, .05, .08):
        for i in range(16, n - 75, 15):
            fa = A["l"][i:i + 15].min() < A["o"][i] * (1 - d) * .999; fb = B["l"][i:i + 15].min() < B["o"][i] * (1 - d) * .999
            if fa or fb: W.append((src, key, t[i], d, fa, fb, A["o"][i + 60] / (A["o"][i] * (1 - d)) - 1, B["o"][i + 60] / (B["o"][i] * (1 - d)) - 1))


T, M, W = [], [], []
for src in ("m1", "idio"):
    for p in sorted((D / src).glob("*.parquet")): sim(fix(pd.read_parquet(p)), p.stem, src, T, M, W)
T = pd.DataFrame(T, columns="src key t th fl s pnl mins gap".split()); M = pd.DataFrame(M, columns="src key t v d s pnl mins alone".split()); W = pd.DataFrame(W, columns="src key t d fa fb ra rb".split())
for n, z in (("T", T), ("M", M), ("W", W)): z["day"] = pd.to_datetime(z.t, unit="s").dt.normalize(); z.to_parquet(D / f"p2_{n}.parquet")
print("files", {s: len(list((D / s).glob("*.parquet"))) for s in ("m1", "idio")})
bp = lambda z: round(float(z) * 1e4)
rt = 2 * (FEE["a"] + FEE["b"])
print("\nT, before slippage, after fees (21 bps). bps a trade: mean | median | without the 10 best | worst | trades | days")
for (src, fl, th), z in T.groupby(["src", "fl", "th"]): q = z.pnl - rt; print(src, dict(o="open ", c="close")[fl], th, bp(q.mean()), bp(q.median()), bp(q.sort_values()[:-10].mean()), bp(q.min()), len(z), z.day.nunique(), "| by year", {int(y): (bp(w.mean()), len(w)) for y, w in q.groupby(z.day.dt.year)}, "| minutes", z.mins.median())
rm = MK["a"] + 3 * 5.5e-4
print("\nM, after fees (18.5 bps), before slippage: mean | median | worst | trades | days | alone = the filled order kept one hour without a hedge")
for (src, d, v, s), z in M.groupby(["src", "d", "v", "s"]): q = z.pnl - rm; print(src, d, {"a": "Binance", "b": "Bybit"}[v], "buy" if s == 1 else "sell", bp(q.mean()), bp(q.median()), bp(q.min()), len(z), z.day.nunique(), "| alone", bp(z.alone.mean()))
print("\nW, bids d under the price of 15 minutes ago, coin an hour later, bps")
for (src, d), z in W.groupby(["src", "d"]):
    b, a, o = z[z.fa & z.fb], z[z.fa & ~z.fb], z[z.fb & ~z.fa]; print(src, d, "both", len(b), bp(b.ra.mean()), bp(b.rb.mean()), "| only Binance", len(a), bp(a.ra.mean()), "| only Bybit", len(o), bp(o.rb.mean()))
z = pd.concat([pd.read_parquet(p, columns=["ao", "ac", "bo", "bc"]).assign(k=p.stem) for p in sorted((D / "m1").glob("*.parquet"))[::40]]); w = z.k == z.k.shift(1)
print("open equals the close of the minute before: Binance", round(float((z.ao == z.ac.shift(1))[w].mean()), 3), "Bybit", round(float((z.bo == z.bc.shift(1))[w].mean()), 3))
