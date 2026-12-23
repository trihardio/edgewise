"""The tide laid over round 19's own IDX books: would standing aside when foreigners are leaving have helped them? Switch = 0.6% of the book, gate acts two sessions after it is read."""
import glob, numpy as np, pandas as pd, panel, lib
from t1 import tide
R = panel.H.parents[1]/"round19"; rng = np.random.default_rng(5); sh = lambda y: y.mean()/y.std()*244**.5; rows = []
for f in sorted(glob.glob(str(R/"*/returns*.csv"))):
    n = f.split("/")[-2]+"/"+f.split("/")[-1][8:-4]
    if not any(k in n for k in ("idx", "leader", "neural_", "rescue_idx", "events/returns_idx", "trend_state")): continue
    x = pd.read_csv(f); x[x.columns[0]] = pd.to_datetime(x[x.columns[0]]); b = x.set_index(x.columns[0]).iloc[:, 0].astype(float)["2020-08-03":]
    if len(b) < 400: continue
    for q in (.4, .5, .6):
        g = (tide > q).reindex(b.index, method="ffill").fillna(False).astype(float).values; p = np.r_[0, 0, g[:-2]]; y = pd.Series(b.values*p-np.abs(np.diff(np.r_[0, p]))*.006, b.index); a = lib.stat(b); s = lib.stat(y)
        pv = np.mean([sh(b.values*v-np.abs(np.diff(np.r_[0, v]))*.006) >= sh(y) for v in (np.roll(p, i) for i in rng.integers(60, len(p)-60, 500))]); rows.append(dict(book=n[:44], q=q, days=len(b), cagr=float(a["cagr"]), sh=float(a["sh"]), dd=float(a["dd"]), g_cagr=float(s["cagr"]), g_sh=float(s["sh"]), g_dd=float(s["dd"]), p=pv)); lib.log("gate", f"s11 {n} tide>{q}", "over round 19 book", f"{a['sh']} -> {s['sh']} p {pv}")
print(pd.DataFrame(rows).to_string(index=False))
