"""Quarter Opener, the survivor. Ten IDX stocks that foreign custodian banks hold most of and that have momentum, bought at the first open of each quarter and sold at the open 15 sessions later; cash in between.
Rank = percentile of (foreign bank and custodian share of the company, KSEI file of the month before) + mean percentile of the 60, 120 and 240-session returns, among stocks with a 20-session median value of Rp 5bn (Rp 2bn before 2020).
The chain: every January the best Sharpe of 24 books (three ranks, four parts of the quarter, 10 or 20 names) over all earlier years trades the next year."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac()
def era(old):
    m = panel_long.load() if old else panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"])
    if old: m = {k: (v[(v.index < "2020-02-01") & (v.index >= "2009-06-01")] if hasattr(v, "index") else v) for k, v in m.items()}
    mv = 2e9 if old else 5e9; days = m["C"].index; C = m["C"].ffill(limit=5); u = (m["val20"] >= mv) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True)
    q = pd.Series(days.to_period("Q"), days); last = q != q.shift(-1); last.iloc[-1] = False; k0 = np.flatnonzero(last.values)     # last session of each quarter: its close decides
    def gate(a, h=15):
        g = np.zeros(len(days), bool)
        for i in k0: g[i + a:i + a + h] = True
        return pd.Series(g, days)
    M = sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; fb = r(ksig.at(W["FIB"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns)); return m, mv, gate, {"mom": M, "liq+mom": r(m["val20"]) + M, "forbank+mom": fb + M}
f = lambda r: (lambda s: f"{s['cagr']}% a year, Sharpe {s['sh']}, drawdown {s['dd']}% | " + " ".join(f"{str(y)[2:]}:{v}" for y, v in s["yr"].items()))(lib.stat(r))
if __name__ == "__main__":
    A = {1: [], 2: []}
    for old in (True, False):
        m, mv, gate, S = era(old); st = "2010-12-20" if old else "2020-07-01"
        for c in A: A[c].append(pd.DataFrame({(s, a, n): lib.book(m, S[s], n=n, every=400, start=st, minval=mv, gate=gate(a), cost=float(c))[0] for s in S for a in (0, 15, 30, 45) for n in (10, 20)}))
    A = {c: pd.concat(x).fillna(0) for c, x in A.items()}; ch = {}
    for c in A:
        o = []
        for y in range(2014, 2027): h = A[1].loc[:f"{y-1}-12-31"]; b = (h.mean() / h.std()).idxmax(); o.append(A[c].loc[str(y), b]); print(y, b, end="; ") if c == 1 else None
        ch[c] = pd.concat(o)
    print("\nchain 2014-26", f(ch[1])); r = ch[1]["2021":]; r2 = ch[2]["2021":]; y = lib.stat(r)["yr"]; best = max(y, key=y.get); print("chain 2021-26", f(r)); print("  at 2x cost", f(r2)); print("  without", best, lib.stat(r[r.index.year != best])["cagr"], "| 2x and without", lib.stat(r2[r2.index.year != best])["cagr"], "| share of days invested", round((r != 0).mean(), 2))
    fx, T, to = lib.book(m, S["forbank+mom"], n=10, every=400, start="2020-12-29", gate=gate(0)); fx = fx["2021":]; print("fixed rule 2021-26", f(fx)); T["q"] = T["in"].dt.to_period("Q"); print("trades", len(T), "win", round((T.ret > 0).mean() * 100), "avg %.1f%% median %.1f%%" % (T.ret.mean() * 100, T.ret.median() * 100), "| turnover a year", round(to, 1), "| best 5 trades are", round(T.ret.nlargest(5).sum() / T.ret.sum(), 2), "of the gain")
    j = pd.read_csv(panel.H.parents[1] / "round19/idx52w/data/jkse.csv", parse_dates=["Date"]).set_index("Date").close.pct_change().reindex(r.index).fillna(0); ew = m["mkt"].reindex(r.index).fillna(0)
    for nm, b in (("IHSG", j), ("equal-weight liquid market", ew)): k = r.std() / b.std(); print(nm, "held", f(b)[:46], "| at the book's volatility", lib.stat(b * k)["cagr"]); print("   first 15 sessions only", f(b.where(gate(0).shift(1).reindex(b.index).fillna(False).astype(bool), 0))[:46])
    rng = np.random.default_rng(1); q = (1 + r).groupby(r.index.to_period("Q")).prod() - 1; q = q[q != 0]; bs = np.array([np.prod(1 + rng.choice(q, len(q))) for _ in range(5000)]); eq = []
    for _ in range(3000): x = np.cumprod(1 + rng.choice(q, 20)); eq.append((1 - x / np.maximum.accumulate(x)).max())
    print("quarters", len(q), "up", int((q > 0).sum()), "mean %.1f%% t %.1f" % (q.mean() * 100, q.mean() / q.std() * len(q) ** .5), "| chance of ending below the start after the same number of quarters", round((bs < 1).mean(), 3), "| chance of a 50% fall in five years", round(np.mean(np.array(eq) > .5), 4))
    for nm, x in (("quarter_opener_rolling", ch[1]["2021":]), ("quarter_opener_fixed", fx)): x.rename("ret").rename_axis("date").to_csv(panel.H / f"returns_{nm}.csv")
    i = m["C"].index[-1]; s = S["forbank+mom"].loc[i].dropna().sort_values(ascending=False); print("ranking on", i.date(), list(s.index[:12])); lib.log("chain", "final_quarter", "24 books", f(r)[:40])
