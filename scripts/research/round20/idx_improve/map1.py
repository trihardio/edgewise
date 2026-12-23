"""What rises while the gate is shut (breadth under 40%)? Mean 20-session return of the best and worst tenth of each fact, bought at the next open, before costs."""
from lib import *
np.seterr(all="ignore"); L = pd.read_parquet(ME.parents[1] / "round19/ml_idx/data/long.parquet"); px = np.load(ME.parents[1] / "round19/ml_idx/data/px.npz"); i, j = L.i.to_numpy(), L.j.to_numpy(); O, C = px["O"], px["Cf"]; idx = pd.DatetimeIndex(px["idx"]); br = px["br"]; n = len(idx)
o = np.where(np.isfinite(O), O, C); h = 20; k = i + h < n; y = np.full(len(i), np.nan, "float32"); y[k] = C[i[k] + h, j[k]] / o[i[k] + 1, j[k]] - 1; y = np.clip(y, -.6, 1.); yr = idx.year.to_numpy()[i]
out = []
for nm, sel in (("shut", br[i] < .4), ("deep", br[i] < .2), ("open", br[i] >= .4)):
    q = sel & (yr >= 2008) & np.isfinite(y); g = pd.Series(y[q]).groupby(i[q]).mean(); e = {"all": g.mean()}
    for f in L.columns[2:]:
        if f.startswith("m_") or L[f].max() > 1.0001 and f != "since_hi": continue
        v = L[f].to_numpy()[q]; v = pd.Series(v).groupby(i[q]).rank(pct=True).to_numpy() if f == "since_hi" else v
        for a, b in ((v >= .9, "hi"), (v <= .1, "lo")):
            z = pd.Series(y[q][a]).groupby(i[q][a]).mean(); t = idx.year.to_numpy()[z.index]; e[f"{f} {b}"] = z.mean(); 
            if nm == "shut": out.append((f"{f} {b}", 100 * z.mean(), 100 * z[t < 2015].mean(), 100 * z[(t >= 2015) & (t < 2020)].mean(), 100 * z[t >= 2020].mean(), 100 * z.groupby(t).mean().gt(0).mean(), 100 * (z - g.reindex(z.index)).mean()))
    s = pd.Series(e) * 100; print(nm, "sessions", q.sum() and len(g), "all", round(s["all"], 2)); print("  best", s.drop("all").nlargest(12).round(1).to_dict())
R = pd.DataFrame(out, columns="fact mean 08-14 15-19 20-26 %years+ excess".split()).sort_values("mean", ascending=False); print(R.head(22).round(1).to_string(index=False))
