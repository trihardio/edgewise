"""Quintile look at every feature on 2012-2019 (development years), then the same on 2020-2026 only when asked with 'late'. yearly % over the month's mean, window H=3 months"""
import sys; from ml import *
d = load(); X, mi, y, mc = d["X"], d["mi"].astype(int), d["y3"], d["mc"]; Y = yr[ME_IX[mi]]; late = len(sys.argv) > 1; ok = ((Y >= 2020) if late else (Y >= 2012) & (Y <= 2019)) & np.isfinite(y); rows = []
z = pd.DataFrame(dict(m=mi, y=np.clip(y, -1, 3)))[ok]; z["y"] -= z.groupby("m").y.transform("mean"); big = mc[ok] >= 1e9
for q, n in enumerate(d["names"]):
    x = X[ok, q]; o = [n]
    for sel in (slice(None), big, ~big):
        a, yy, m = x[sel], z.y.values[sel], z.m.values[sel]; h, l = a > .6, (a < -.6); s = pd.Series(yy[h]).groupby(m[h]).mean() - pd.Series(yy[l]).groupby(m[l]).mean(); o += [yy[h].mean() * 400, yy[l].mean() * 400, s[::3].mean() / s[::3].std() * np.sqrt(len(s[::3]))]
    rows.append(o)
t = pd.DataFrame(rows, columns="f hi lo t hiB loB tB hiS loS tS".split()).set_index("f").round(1); t["k"] = t.t.abs(); t = t.sort_values("k", ascending=False).drop(columns="k"); t.to_csv(D / f"ic{'late' if late else 'dev'}.csv"); print(t.head(46).to_string())
