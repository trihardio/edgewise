"""Picks and grades: the lab's saved rolling choice on my results, my refits, paired gain over the neural rank alone, winners capped, VWAP fill, random picks."""
import d1; from d1 import *
A = Acc(); days, yr = A.days, A.yr; f = np.load(D / "f20.npy"); mo = yr * 12 + np.asarray(days.month); T, N = f.shape; LD = ME.parent / "picks_idx/data"
def pick(s, m, k=3): return A.order(np.where(m, s, np.nan), k)
def val(o, f=f): return np.where(o >= 0, np.take_along_axis(f, np.maximum(o, 0), 1), np.nan)
def rep(n, o, y0=2015, f=f, ref=None):
    v = val(o, f); q = yr >= y0; a = v[q]; a = a[np.isfinite(a)]; d = pd.Series(np.nanmean(np.where(np.isfinite(v), v, np.nan), 1)); m = d[q].groupby(mo[q]).mean().dropna(); ex = np.delete(m.to_numpy(), np.flatnonzero(m.index // 12.0001 == 2025)); w = np.minimum(a, .3)
    s = f"{n:34} mean {100 * a.mean():5.2f} up {100 * (a > 0).mean():.1f} med {100 * np.median(a):5.2f} cap30 {100 * w.mean():5.2f} ex25 {100 * np.nanmean(v[q & (yr != 2025)]):.2f} t(month) {m.mean() / m.std() * len(m) ** .5:.1f}"
    if ref is not None: r = pd.Series(np.nanmean(val(ref, f), 1)); g = (d - r)[q].groupby(mo[q]).mean().dropna(); s += f" | over ref {100 * g.mean():+.2f} t {g.mean() / g.std() * len(g) ** .5:.1f}"
    print(s, "|", *[f"{100 * np.nanmean(v[yr == y]):.1f}" for y in range(2015, 2027)], flush=True)
import warnings; warnings.filterwarnings("ignore")
S, liq = scores("lab"); A.pool = liq; neu = pick(S[0], liq); vot = pick(np.where(S[1] > 0, S[1], np.nan), liq)
ld = pd.DatetimeIndex(np.load(LD / "days.npy")); ln = np.load(LD / "names.npy").astype(str); ci = pd.Index(np.load(D / "base.npz")["names"].astype(str)).get_indexer(ln); r = np.load(LD / "rolling_lean_30.npy"); t0 = ld.searchsorted(pd.Timestamp("2010-01-01")); ro = np.full((T, 3), -1); x = days.get_indexer(ld[t0:]); ro[x[x >= 0]] = np.where(r >= 0, ci[np.maximum(r, 0)], -1)[x >= 0]
rep("lab rolling choice", ro, ref=neu); o = {}
for t in ("lab", "1", "2", "3", "123", "blind"):
    S, liq = scores(t); o[t] = pick(form(S, liq, *FORMS["six 5%"]), liq); rep(f"six 5%, trees {t}", o[t], ref=neu)
    c = (nz(S) >= .95).sum(0); g = np.where(c >= 4, "A", np.where(c == 3, "B", np.where(c >= 1, "C", np.where(S[2] < .4, "F", "D")))); m = liq & np.isfinite(S[2]) & np.isfinite(f) & (yr >= 2013)[:, None]
    print("     grades: ", *[f"{x} n{int((m & (g == x)).sum())} {100 * f[m & (g == x)].mean():+.1f}% up {100 * (f[m & (g == x)] > 0).mean():.0f}%" for x in "ABCDF"], "| A up by year", *[f"{100 * (f[m & (g == 'A') & (yr == y)[:, None]] > 0).mean():.0f}" for y in range(2013, 2027)])
rep("neural alone", neu); rep("vote alone", vot, ref=neu); h = np.load(D / "f20late.npy"); rep("lab six, one day late", o["lab"], f=h)
same = np.mean([[len(set(a) & set(b)) / 3 for a, b in zip(o[u][yr >= 2015], o[w][yr >= 2015])] for u, w in (("1", "2"), ("2", "3"), ("lab", "1"))], 1); print("share of the first three that stays with another refit: 1/2, 2/3, lab/1", same.round(2))
rng = np.random.default_rng(1); R = []
for k in range(50):
    s = rng.random((T, N)) ; s = np.where(np.arange(T)[:, None] % 20 == 0, s, np.nan); s = pd.DataFrame(s).ffill(limit=19).to_numpy(); R.append(np.nanmean(val(pick(np.where(calm(liq) >= .8, s, np.nan) if k == 0 else np.where(STR, s, np.nan), liq))[yr >= 2015])) if k else (globals().__setitem__("STR", calm(liq) >= .8))
print("random three from the strongest fifth: mean", round(100 * np.mean(R), 2), "best of 49", round(100 * max(R), 2))
b = pd.DataFrame(dict(j=o["lab"][yr >= 2015].ravel(), q=np.repeat((yr * 4 + (np.asarray(days.month) - 1) // 3)[yr >= 2015], 3), v=val(o["lab"])[yr >= 2015].ravel())).dropna(); s = b.groupby(["j", "q"]).v.sum().sort_values(ascending=False); print("stock-quarters", len(s), "without the best 25:", round(100 * s.iloc[25:].sum() / (len(b) - b.set_index(["j", "q"]).index.isin(s.index[:25]).sum()), 2), "| share of the total", round(s.iloc[:25].sum() / s.sum(), 2))
