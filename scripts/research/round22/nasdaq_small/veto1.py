"""Do small-company warning filings mark the bad picks of Filing Drift? Picks of the live fill (first auction), return over 21 sessions minus IWM, with and without each kind of filing in the W sessions before"""
from lib22 import *
z = np.load(W / "fd.npz"); e = {k: z[k] for k in z.files}; g = e["g"]; y = e["y21"]; s = e["a"].astype(int) + 1
def picks(e, g, th=.98, lo=5e7, hi=3e8, hsm=.015): return np.flatnonzero((g > th) & (e["mc"] >= lo) & (e["mc"] < hi) & (e["hs"] < hsm) & (e["px"] >= 2))
fl = pd.read_parquet(W / "flags.parquet"); by = {t: q.groupby("j").k.apply(np.sort).to_dict() for t, q in fl.groupby("t")}
def had(t, j, s, w):
    d = by[t]; o = np.zeros(len(j), bool)
    for i, (q, x) in enumerate(zip(j, s)):
        v = d.get(q)
        if v is not None: a = np.searchsorted(v, x, "right"); o[i] = a > 0 and x - v[a - 1] < w
    return o
print("cols", y.shape, np.nanmean(y)); O_ = []
for band, (lo, hi) in {"50-300m": (5e7, 3e8), "50m-2bn": (5e7, 2e9)}.items():
    k = picks(e, g, .97, lo, hi); k = k[(yr[s[k]] >= 2014) & np.isfinite(y[k])]; print(band, len(k), "mean", round(100 * y[k].mean(), 2))
    for t in by:
        for w in (63, 126):
            m = had(t, e["j"][k], s[k], w)
            if m.sum() < 25: continue
            a, ta, n = cm(y[k][m], s[k][m]); b, _, _ = cm(y[k][~m], s[k][~m]); O_.append((band, t, w, n, round(100 * a, 1), round(100 * b, 1), round((a - b) / (a / ta), 1) if ta else 0))
o = pd.DataFrame(O_, columns=["band", "t", "w", "n", "flagged", "rest", "tdiff"]); o.to_csv(W / "veto1.csv", index=False)
for b, q in o[o.w == 126].groupby("band"): q = q.assign(d=q.flagged - q.rest).sort_values("d"); print(q.drop(columns=["band", "w"]).head(16).to_string(index=False)); print(q.drop(columns=["band", "w"]).tail(6).to_string(index=False))
