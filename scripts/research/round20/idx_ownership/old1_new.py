"""The pre-registered look at the months before 2020 (KSEI holdings on Yahoo prices, survivors only: compare rules with each other, do not read the level)."""
import numpy as np, pandas as pd, panel, panel_long, lib, ksig, sys
W = ksig.frac(); m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20"]); days = m["C"].index; C = m["C"]; mv = 5e9; u = (m["val20"] >= mv) & m["traded"]; first = pd.Timestamp("2020-08-03")
r = lambda s: s.where(u).rank(axis=1, pct=True); hold = lambda w: ksig.at(w, days).reindex(days).ffill(limit=25).reindex(columns=C.columns); mom = r(C/C.shift(120)-1); F6 = r(hold(W["F"]-W["F"].shift(6))); rows = []
x = pd.read_parquet(panel.D/"own.parquet"); x["me"] = pd.to_datetime(x.file); x["fs"] = x[[c for c in x if c.startswith("F_")]].sum(axis=1); p = lambda c: x.drop_duplicates(["me","code"], keep="last").pivot(index="me", columns="code", values=c).astype(float)
fs, px, num = p("fs"), p("price"), p("num"); sp = num/num.shift(1); prev = fs.shift(1)*sp.where((sp > 1.9) | (sp < .6), 1); dv = ((fs-prev)*px).where(prev.notna()); cap = (fs*px).sum(axis=1)*.03; dv = dv.clip(upper=cap, lower=-cap, axis=0); flow = dv.sum(axis=1)/(fs*px).sum(axis=1)
pc = lambda s: s.rolling(24, min_periods=12).rank(pct=True); tide = (pc(flow)+pc(flow.rolling(2).mean()))/2; tide.index = tide.index.to_period("M"); t = ksig.at(tide.to_frame("t"), days).t.reindex(days).ffill(limit=25); gate = t > .6; print("tide on", round(gate[first:].mean(), 2), "months", gate[first:].resample("ME").last().sum())
for s, q in {"mom": mom, "F6xmom": F6*mom, "F6": F6}.items():
    for g in (None, gate):
        for n in (10, 20): lib.run(m, q, f"oldtest-on-new {s}{'|tide' if g is not None else ''}|{n}", rows, n=n, every=20, start=str(first.date()), minval=mv, gate=g)
print(pd.DataFrame(rows).to_string(index=False)); sh = lambda y: y.mean()/y.std()*244**.5
j = pd.read_csv(panel.H.parents[1]/"round19/idx52w/data/jkse.csv"); dc = [c for c in j if c.lower() in ("date","time","datetime")][0]; j[dc] = pd.to_datetime(j[dc]).dt.tz_localize(None).dt.normalize(); jr = j.drop_duplicates(dc).set_index(dc)[[c for c in j if c.lower() == "close"][0]].astype(float).pct_change()
rng = np.random.default_rng(3)
for nm, b in {"EW": m["mkt"], "JKSE": jr}.items():
    b = b.reindex(days)[first:].fillna(0); g = gate.reindex(b.index).fillna(False).astype(float).values; g = np.r_[0, g[:-1]]; mo = [np.roll(g, s) for s in rng.integers(40, len(g)-40, 1000)]; a = sh(b.values*g); print(nm, "hold", round(sh(b), 2), "tide", round(a, 2), "off", round(sh(b.values*(1-g)), 2), "p", np.mean([sh(b.values*q) >= a for q in mo]), "on/off %/yr", round(b[g > 0].mean()*24400, 1), round(b[g == 0].mean()*24400, 1)); lib.log("gate", f"oldtest-on-new {nm} monthly tide", "pre-registered", f"{a:.2f}")
