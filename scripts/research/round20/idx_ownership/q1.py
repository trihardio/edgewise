"""Quarter Opener: hold stocks only in the first sessions of each quarter. Real books (lots, ticks, fees, locks) in both eras; every version's daily returns are kept for the rolling chain. q1.py old|new"""
import sys, numpy as np, pandas as pd, panel, panel_long, lib, ksig
era = sys.argv[1]; old = era == "old"; m = panel_long.load() if old else panel.load(["O", "C", "close", "adj", "traded", "lock_up", "lock_dn", "value", "val20"])
if old: m = {k: (v[v.index < "2020-02-01"] if hasattr(v, "index") else v) for k, v in m.items()}
mv = 2e9 if old else 5e9; st = "2010-03-31" if old else "2020-06-30"; days = m["C"].index; C = m["C"].ffill(limit=5); u = (m["val20"] >= mv) & m["traded"]; r = lambda s: s.where(u).rank(axis=1, pct=True); q = pd.Series(days.to_period("Q"), days)
# session number inside the quarter, counted so that the last session of the old quarter is 0 (its close decides, the next open fills)
last = q != q.shift(-1); last.iloc[-1] = pd.Timestamp(days[-1]) == pd.offsets.BQuarterEnd().rollforward(days[-1]); n0 = q.groupby(q).cumcount() + 1; n0[last] = 0
gate = lambda a, h: (n0 >= a) & (n0 < a + h)
mom = {k: r(C / C.shift(k) - 1) for k in (60, 120, 240)}; M = (mom[60] + mom[120] + mom[240]) / 3; liq = r(m["val20"]); S = {"mom": M, "liq": liq, "liq+mom": liq + M}
if (days >= "2010-12").any(): lid = ksig.at(ksig.frac()["LID"], days).reindex(days).ffill(limit=45).reindex(columns=C.columns); S["retail+mom"] = r(lid) + M
W = ksig.frac(); ho = lambda w: r(ksig.at(w, days).reindex(days).ffill(limit=45).reindex(columns=C.columns)); S["forown6xmom"] = ho(W["F"] - W["F"].shift(6)) * M; S["corp1+mom"] = ho(W["LCP"] - W["LCP"].shift(1)) + M; S["forbank+mom"] = ho(W["FIB"]) + M
if not old:
    x = pd.concat([panel.load(["fbuy", "fsell"])[k] for k in ("fbuy", "fsell")], keys=("b", "s"), axis=1); net = ((x["b"] - x["s"]) * m["close"]).fillna(0); val = m["value"].fillna(0); S["flowxmom"] = r(sum(r(net.rolling(k).sum() / val.rolling(k).sum()) for k in (60, 120, 180))) * M
rows = []; R = {}; sel = [(s, h, n) for s in S for h in (5, 10, 15, 20) for n in (10, 20)]
for s, h, n in sel:
    for c in (1, 2): nm = f"{s}|{h}|{n}|{c}"; R[nm] = lib.run(m, S[s], f"q1 {era} {nm}", rows, n=n, every=400, start=st, minval=mv, gate=gate(0, h), cost=float(c))
for s in ("mom", "liq+mom"):      # the same book in the other parts of the quarter, and all the time
    for a in (15, 30, 45): R[f"{s}|from{a}"] = lib.run(m, S[s], f"q1 {era} {s} from {a}", rows, n=20, every=400, start=st, minval=mv, gate=gate(a, 15))
    R[f"{s}|always"] = lib.run(m, S[s], f"q1 {era} {s} always", rows, n=20, every=20, start=st, minval=mv)
pd.DataFrame(R).astype("float32").to_parquet(panel.D / f"q1_{era}.parquet"); d = pd.DataFrame(rows); d["name"] = d.name.str[3:]; print(d[~d.name.str.endswith("|2")].drop(columns=["n"]).to_string(index=False))
