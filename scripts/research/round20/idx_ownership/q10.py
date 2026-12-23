"""Could the quarter's start have been found from earlier years? The chain may choose any quarter of the quarter (start 0, 15, 30, 45) and the ranks; and ranks built on who sold at the quarter's end."""
import sys, numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); rows = []; A = []
for era in ("old", "new"):
    old = era == "old"; m = panel_long.load() if old else panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20", "fbuy", "fsell"])
    if old: m = {k: (v[(v.index < "2020-02-01") & (v.index >= "2009-06-01")] if hasattr(v, "index") else v) for k, v in m.items()}
    mv = 2e9 if old else 5e9; st = "2010-12-20" if old else "2020-07-01"; days = m["C"].index; C = m["C"].ffill(limit=5); u = (m["val20"] >= mv) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); q = pd.Series(days.to_period("Q"), days); last = q != q.shift(-1); last.iloc[-1] = False; k0 = np.flatnonzero(last.values)
    def gate(a, h=15):
        g = np.zeros(len(days), bool)
        for i in k0: g[i + a:i + a + h] = True
        return pd.Series(g, days)
    M = sum(r(C / C.shift(k) - 1) for k in (60, 120, 240)) / 3; fb = r(ksig.at(W["FIB"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns)); S = {"mom": M, "liq+mom": r(m["val20"]) + M, "forbank+mom": fb + M}; R = {}
    for s in S:
        for a in (0, 15, 30, 45):
            for n in (10, 20): R[f"{s}|{a}|{n}"] = lib.run(m, S[s], f"q10 {era} {s}|{a}|{n}", rows, n=n, every=400, start=st, minval=mv, gate=gate(a))
    A.append(pd.DataFrame(R))
    if not old:
        net = ((m["fbuy"] - m["fsell"]) * m["close"]).fillna(0); val = m["value"].fillna(0); sold = r(-(net.rolling(10).sum() / val.rolling(10).sum())); l10 = r(-(C / C.shift(10) - 1)); xt = {"sold10": sold, "sold10+forbank": sold + fb, "sold10+mom": sold + M, "sold10+forbank+mom": sold + fb + M, "bought10+forbank+mom": -sold + fb + M, "loser10+forbank+mom": l10 + fb + M}; w = []
        for s, x in xt.items(): lib.run(m, x, f"q10 {s}", w, n=10, every=400, start="2020-12-29", gate=gate(0))
        print(pd.DataFrame(w).to_string(index=False))
A = pd.concat(A).fillna(0); f = lambda r: (lambda s: f"{s['cagr']} sh {s['sh']} dd {s['dd']} " + str(s["yr"]))(lib.stat(r))
for k in (1, 3):
    o = []; pk = {}
    for y in range(2014, 2027): h = A.loc[:f"{y-1}-12-31"]; t = list((h.mean() / h.std()).nlargest(k).index); pk[y] = t; o.append(A.loc[str(y), t].mean(axis=1))
    c = pd.concat(o); print("choose the window too, best", k, "2014-26", f(c)); print("   2021-26", f(c["2021":])); print("   ", pk if k == 1 else ""); lib.log("chain", f"q10 window chosen by the chain, best {k}", "", f(c)[:30])
