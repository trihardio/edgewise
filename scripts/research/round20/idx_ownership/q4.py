"""The window started 0 to 57 sessions into the quarter: does the book peak at the quarter's start? Three stock ranks, 2020-07 to 2026, plus 200 random windows of the same length (one a quarter) and random stocks inside the true window."""
import numpy as np, pandas as pd, panel, lib, ksig
m = panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"]); days = m["C"].index; C = m["C"].ffill(limit=5); u = (m["val20"] >= 5e9) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True)
q = pd.Series(days.to_period("Q"), days); last = q != q.shift(-1); last.iloc[-1] = False; k0 = np.flatnonzero(last.values); st = "2020-06-30"; k0 = k0[days[k0] >= st]
M = sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; W = ksig.frac(); fb = r(ksig.at(W["FIB"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns)); S = {"forbank+mom": fb + M, "mom": M}
def gate(offs, h=15):
    g = np.zeros(len(days), bool)
    for i, o in zip(k0, offs): g[i + o:i + o + h] = True
    return pd.Series(g, days)
sh = lambda s, g, n=10: lib.stat(lib.book(m, s, n=n, every=400, start=st, gate=g)[0])
for nm, s in S.items():
    o = [sh(s, gate([a] * len(k0))) for a in range(-15, 48, 5)]; print(nm, "start: cagr/sharpe", " ".join(f"{a}:{x['cagr']:.0f}/{x['sh']:.1f}" for a, x in zip(range(-15, 48, 5), o))); lib.log("luck", f"q4 {nm} window start profile", "13 starts", "see out/q4.txt")
rng = np.random.default_rng(5); true = float(sh(S["forbank+mom"], gate([0] * len(k0)))["sh"]); x = [float(sh(S["forbank+mom"], gate(rng.integers(-15, 45, len(k0))))["sh"]) for _ in range(100)]; print("true", true, "random windows mean %.2f p90 %.2f max %.2f p %.2f" % (np.mean(x), np.quantile(x, .9), max(x), np.mean([v >= true for v in x])))
x = [float(sh(pd.DataFrame(rng.random(u.shape), u.index, u.columns).where(u), gate([0] * len(k0)))["sh"]) for _ in range(40)]; print("random stocks in the true window: mean %.2f p90 %.2f max %.2f" % (np.mean(x), np.quantile(x, .9), max(x))); lib.log("luck", "q4 random windows and random stocks", "100 and 40 draws", f"true {true}")
rr, T, to = lib.book(m, S["forbank+mom"], n=10, every=400, start=st, gate=gate([0] * len(k0))); print("trades", len(T), "win", round((T.ret > 0).mean() * 100), "avg", round(T.ret.mean() * 100, 2), "median", round(T.ret.median() * 100, 2), "top10 share", round(T.ret.nlargest(10).sum() / T.ret.sum(), 2)); e = (1 + rr).groupby(rr.index.to_period("Q")).prod() - 1; print("quarters", (e * 100).round(1).to_dict())
