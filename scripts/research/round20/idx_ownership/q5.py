"""Quarter Opener, the details: start and length by single sessions, both eras; number of names, size, costs, late fill."""
import sys, numpy as np, pandas as pd, panel, panel_long, lib, ksig
W = ksig.frac(); rows = []
for era in ("new", "old"):
    old = era == "old"; m = panel_long.load() if old else panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"])
    if old: m = {k: (v[(v.index < "2020-02-01") & (v.index >= "2010-01-01")] if hasattr(v, "index") else v) for k, v in m.items()}
    mv = 2e9 if old else 5e9; st = "2010-12-20" if old else "2021-01-20" if False else "2020-12-29"; days = m["C"].index; C = m["C"].ffill(limit=5); rk = lambda mv: (lambda u: (lambda s: s.where(u).rank(axis=1, pct=True)))((m["val20"] >= mv) & m["traded"])
    q = pd.Series(days.to_period("Q"), days); last = q != q.shift(-1); last.iloc[-1] = False; k0 = np.flatnonzero(last.values); k0 = k0[(days[k0] >= st)]
    fb = ksig.at(W["FIB"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns); mo = [C / C.shift(k) - 1 for k in (60, 120, 240)]
    def S(v=mv): r = rk(v); return r(fb) + sum(r(x) for x in mo) / 3
    def gate(a, h):
        g = np.zeros(len(days), bool)
        for i in k0: g[max(0, i + a):i + a + h] = True
        return pd.Series(g, days)
    s = S(); run = lambda nm, s, g, **k: lib.run(m, s, f"q5 {era} {nm}", rows, **{**dict(n=10, every=400, start=st, minval=mv, gate=g), **k})
    for a in (-4, -3, -2, -1, 0, 1, 2, 3): run(f"start {a}, sell on 15", s, gate(a, 15 - a))
    for h in (3, 5, 8, 12, 18, 25): run(f"hold {h}", s, gate(0, h))
    for n in (5, 15, 20, 30): run(f"n {n}", s, gate(0, 15), n=n)
    for v in (1e10, 2e10, 5e10): run(f"value over {v/1e9:.0f}bn", S(v), gate(0, 15), minval=v)
    run("2x cost", s, gate(0, 15), cost=2.); run("3x cost", s, gate(0, 15), cost=3.); run("Rp 1bn account", s, gate(0, 15), eq0=1e9); r = rk(mv); run("foreign bank share only", r(fb), gate(0, 15)); run("low foreign bank + mom", -r(fb) + sum(r(x) for x in mo) / 3, gate(0, 15))
d = pd.DataFrame(rows); d["name"] = d.name.str[3:]; d.to_csv(panel.H / "out/q5.csv", index=False)
for e in ("new", "old"): print(d[d.name.str.startswith(e)].drop(columns=["to", "n"]).dropna(axis=1, how="all").to_string(index=False))
