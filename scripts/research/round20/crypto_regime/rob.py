"""Neighbours of the as-one seller (all3, every weekday, both keys >= 0.6 and >= 0.5): lags, windows, single facts, coins, worst case by contract."""
import wd1, op4, io, contextlib
from wd1 import *
A = lambda k=">.6", cm=1.: sum(bk1(d, s, k, cm=cm) for d in range(7) for s in KS) / 21
base = wd1.ST.copy(); F = pd.read_parquet(DD / "facts_one.parquet"); op4.F = F; out = []
def go(nm, st, k=">.6", a="2021"): wd1.ST = st; x = A(k)[a:]; log("seller_near", f"{nm} {k}", x)
for k in (">.6", ">.5"): go("base", base, k)
for l in (1, 2, 5, 10, 20): go(f"state {l} days late", base.shift(l))
for w in (180, 365, 1500): go(f"state window {w}", F.apply(lambda s: s.rolling(w, min_periods=120).rank(pct=True)).mean(axis=1).shift(1))
for f_ in F: go(f"{f_} only", F[f_].rolling(730, min_periods=180).rank(pct=True).shift(1))
go("fixed level corr30>.5 & no percentile", ((F.corr30.shift(1) - .3) / .4).clip(0, 1)); go("state low (wrong side)", 1 - base); wd1.ST = base
for c in ("BTC", "ETH"):
    o = 0; ix, dv = U[c]
    for d in range(7):
        for s in KS: days, u = U[1., c, d, s]; w = np.minimum(KEY[">.6"](np.nan_to_num(dv[days])), KEY[">.6"](np.nan_to_num(base.reindex(ix).to_numpy()[days]))); o = o + pd.Series(w @ u / 21, ix)
    log("seller_near", f"{c} alone", o["2021":"2026-12-21"])
T = pd.read_parquet(DD / "sl_trades.parquet"); T["worst"] = T.wing - T.credit + T.cost; g = T[(T.st >= .6) & (T.dv >= .6)]; print("worst possible loss of one 7-day trade, % of its notional", (100 * g.groupby("k").worst.median()).round(1).to_dict(), "worst seen", (100 * (g.gross - g.cost).groupby(g.k).min()).round(1).to_dict(), "typical credit", (100 * g.groupby("k").credit.median()).round(1).to_dict()); nw = g.d.nunique(); print("Fridays with both keys >= .6:", nw, "win rate", round(((g.gross - g.cost) > 0).mean(), 2), "average trade in units of its worst loss", round(((g.gross - g.cost) / g.worst).mean(), 3)); h = T[(T.st >= .6) & (T.dv >= .6) & (T.d >= "2021")]; print("2021 on: Fridays", h.d.nunique(), "win", round(((h.gross - h.cost) > 0).mean(), 2), "R", round(((h.gross - h.cost) / h.worst).mean(), 3))
