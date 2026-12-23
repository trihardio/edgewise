"""Books on KSEI holder-type changes, 2020-26: refreshed when the new month's file is out (signal on session 1, fill on session 2)."""
import numpy as np, pandas as pd, panel, lib, ksig
W = ksig.frac(); m = panel.load(["O","C","close","adj","traded","lock_up","lock_dn","value","val20","fbuy","fsell"]); days = m["C"].index; C = m["C"]; u = (m["val20"] >= 5e9) & m["traded"]
val = m["value"].fillna(0); fb = (m["fbuy"]*m["close"]).fillna(0); fs = (m["fsell"]*m["close"]).fillna(0); net = fb-fs; z = lambda n: (net.sum(axis=1).rolling(n).sum()/(fb+fs).sum(axis=1).rolling(n).sum()).rolling(500, min_periods=120).rank(pct=True); tide = (z(20)+z(40)+z(60))/3 > .6
r = lambda s: s.where(u).rank(axis=1, pct=True); hold = lambda w: ksig.at(w, days).reindex(days).ffill(limit=25).reindex(columns=C.columns); ch = lambda k, n: r(hold(W[k]-W[k].shift(n))); lv = lambda k: r(hold(W[k])); mom = r(C/C.shift(120)-1); f120 = r(net.rolling(120).sum()/val.rolling(120).sum())
S = {"mom": mom, "CP1": ch("LCP", 1), "CP1xmom": ch("LCP", 1)*mom, "CP3xmom": ch("LCP", 3)*mom, "FMF6": ch("FMF", 6), "FMF6xmom": ch("FMF", 6)*mom, "FIBl": lv("FIB"), "FIBlxmom": lv("FIB")*mom, "FIBlxCP1": lv("FIB")*ch("LCP", 1), "CP1xFMF6xmom": ch("LCP", 1)*ch("FMF", 6)*mom, "F6xmom": ch("F", 6)*mom, "F3xmom": ch("F", 3)*mom, "-ID3xmom": (1-ch("LID", 3))*mom, "-INST1xmom": (1-ch("INST", 1))*mom, "CP1xf120xmom": ch("LCP", 1)*f120*mom, "SC3xmom": ch("LSC", 3)*mom, "HHIxmom": lv("hhi")*mom}
rows = []; ms = ksig.at(W["num"], days).index; first = pd.Series(False, days); first[ms] = True
for s, q in S.items():
    for g in (None, tide):
        for n in (10, 20): lib.run(m, q.where(first, np.nan) if False else q, f"{s}{'|tide' if g is not None else ''}|{n}", rows, n=n, every=20, start="2021-02-02", gate=g)
print(pd.DataFrame(rows).to_string(index=False))
