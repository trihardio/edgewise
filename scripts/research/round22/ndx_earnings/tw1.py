"""Taiwan's monthly sales (all out by the 10th to 12th) and US stocks: link of every US stock to every Taiwanese stock from two years of weekly returns; signal = link-weighted sales surprise; what follows from the first US open after the Taiwanese signal day."""
import sys; sys.dont_write_bytecode = True
from lab import *
z = np.load(D.parents[2] / "round21/monthly_sales/data/tw.npz", allow_pickle=True); td = z["days"].astype("datetime64[D]"); C_ = pd.DataFrame(z["C"]).ffill(limit=250).values; sue, rec, acc, yoy, V, sig = (z[k] for k in ("sue", "rec", "acc1", "yoy", "V", "sig")); M = len(sig); V = np.nan_to_num(V)
print("months", M, str(sig[0]), str(sig[-1]), "Taiwan names", C_.shape, "finite sue by year", {int(a): int(np.isfinite(sue[12 * a:12 * a + 12]).sum() / 12) for a in range(0, 15, 3)})
def weekly(r, d):
    w = (d.astype("datetime64[D]").astype(int) - 1) // 7; u, i = np.unique(w, return_inverse=True); o = np.zeros((len(u), r.shape[1]), "f4"); np.add.at(o, i, r); return u, o
tr = np.zeros_like(C_, dtype="f4"); tr[1:] = np.clip(np.nan_to_num(np.log(C_[1:] / C_[:-1])), -.11, .11); tw_u, TW = weekly(tr - np.nanmean(tr, 1, keepdims=True), td); del tr, C_
A = np.array(abn()); C = np.array(cabn()); OC_ = np.array(oc()); mc = np.array(MC); live = np.arange(T)[:, None] <= last; us_u, US = weekly(np.clip(A, -.3, .3), days); k = events(); k = k[k.prt]
def pr(x): return pd.Series(x).rank(pct=True).values
def xsec(X): X = X - X.mean(0); return X / (X.std(0) + 1e-9)
semi = np.isin(sic, (3674, 3559, 3672, 3670, 3677, 3678, 3679, 3825)); hard = semi | np.isin(sic // 10, (357, 366, 367)); rows = []; keep = {}
for m in range(26, M):
    if np.isnat(sig[m]): continue
    t = int(np.searchsorted(days, sig[m], side="right"))          # first US session after the Taiwanese signal day; bought at its open
    if t + 5 >= T: continue
    w1 = (days[t - 1].astype(int) - 1) // 7; a, b = np.searchsorted(us_u, [w1 - 104, w1]); at = np.searchsorted(tw_u, us_u[a:b]); ok_u = np.flatnonzero((np.nan_to_num(mc[t - 1]) >= 1e9) & live[min(t + 1, T - 1)] & (np.abs(US[a:b]).sum(0) > 0)); liq = np.flatnonzero((V[m] >= 2e7) & np.isfinite(sue[m]))
    X, Y = US[a:b][:, ok_u], TW[np.minimum(at, len(tw_u) - 1)][:, liq]; X = xsec(X - X.mean(1, keepdims=True)); Y = xsec(Y); c = X.T @ Y / len(X)
    fac = {n: np.nan_to_num(pr(v[m][liq]) - .5) for n, v in (("sue", sue), ("rec", rec), ("acc", acc))}; mix = sum(fac.values()) / 3
    top = np.argpartition(-c, 14, 1)[:, :15]; tw_ = np.take_along_axis(c, top, 1); w = np.maximum(tw_, 0); s1 = (w * mix[top]).sum(1) / (w.sum(1) + 1e-6); s2 = c @ mix; link = tw_.mean(1); s3 = (w * fac["sue"][top]).sum(1) / (w.sum(1) + 1e-6)
    g = np.nan_to_num(OC_[t, ok_u]); f = lambda h: np.where(t + h - 1 < T, C[min(t + h, T), ok_u] - C[t + 1, ok_u] + g, np.nan)
    rows.append(pd.DataFrame(dict(m=m, t=t, q=ok_u, s1=s1, s2=s2, s3=s3, link=link, level=np.nanmean((yoy[m][liq] > yoy[m - 1][liq]) - .5), r1=g, r5=f(5), r10=f(10), r21=f(21) if t + 21 <= T else np.nan, mc=mc[t - 1, ok_u])))
r = pd.concat(rows, ignore_index=True); r["nas"] = nas[r.q]; r["semi"] = semi[r.q]; r["hard"] = hard[r.q]; r["y"] = yr[r.t]
# next own report inside 30 sessions
kd = {q: g.rd.values for q, g in k.groupby("q")}; kx = {q: g.x0.values for q, g in k.groupby("q")}; x0 = np.full(len(r), np.nan)
for q, ix in r.groupby("q").groups.items():
    if q in kd: i = np.searchsorted(kd[q], r.t.values[ix], side="right"); g_ = i < len(kd[q]); i2 = np.minimum(i, len(kd[q]) - 1); x0[ix] = np.where(g_ & (kd[q][i2] - r.t.values[ix] <= 30), kx[q][i2], np.nan)
r["x0"] = x0; r.to_parquet(D / "tw1.parquet"); print("rows", len(r), "months", r.m.nunique(), "mean link", round(r.link.mean(), 3), "semi link", round(r[r.semi].link.mean(), 3), "names a month", {k_: int(r[r[k_]].groupby("m").size().mean()) for k_ in ("semi", "hard", "nas")})
def tab(lab, u):
    for s in ("s1", "s3", "s2"):
        o = []
        for y in ("r1", "r5", "r10", "r21", "x0"):
            v = r[u & np.isfinite(r[y])]; ic, sp, yy = [], [], []
            for m, g in v.groupby("m"):
                if len(g) < (15 if y != "x0" else 10): continue
                a = g[s].rank(pct=True).values; b = np.clip(g[y].values, -.4, .4); ic.append(np.corrcoef(a, pd.Series(b).rank())[0, 1]); sp.append(b[a > .8].mean() - b[a <= .2].mean()); yy.append(g.y.iloc[0])
            sp = np.array(sp); yy = np.array(yy); o.append("%s ic %+.3f fifth %+.2f(%.1f) late %+.2f" % (y, np.mean(ic), 100 * sp.mean(), sp.mean() / sp.std() * np.sqrt(len(sp)), 100 * sp[yy >= 2020].mean()))
        print(f"{lab:22s} {s}", len(sp), " | ".join(o), flush=True)
b2 = r.mc >= 2e9
tab("semis", r.semi); tab("hardware", r.hard); tab("hardware nas 2bn+", r.hard & r.nas & b2); tab("strong link, all", r.link > r.groupby("m").link.transform(lambda x: x.quantile(.8))); tab("all 2bn+", b2)
g = r[r.semi].groupby("m").agg(level=("level", "first"), r5=("r5", "mean"), r21=("r21", "mean"), y=("y", "first"), s=("s1", "mean")).dropna()
for c in ("level", "s"): v = g[c].rolling(24, min_periods=12).rank(pct=True); print("US semis basket against QQQ, 21 sessions, by Taiwan", c, "high third %+.2f low third %+.2f, corr %.2f n %d" % (100 * g.r21[v > .67].mean(), 100 * g.r21[v < .33].mean(), np.corrcoef(g[c], g.r21)[0, 1], len(g)))
