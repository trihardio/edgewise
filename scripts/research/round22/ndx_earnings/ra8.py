"""Leaders that gap 3+ sd overnight for ANY reason, not only a report: do the linked names follow from open to close? Daily table (first print). Report leaders for comparison. -> data/ra8.parquet"""
from lab import *
A = np.array(abn()); OC_ = np.array(oc()); GAP = A - OC_; mc = np.array(MC); dv = np.array(np.load(D / "dv20.npy", mmap_mode="r")); sd_ = np.array(next(facts())); P_ = np.array(P); PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); k = events(); rep_ = np.zeros((T, N), bool); rep_[k.rd, k.q] = True; rows = []
for t in range(130, T):
    g = np.clip(GAP[t] / sd_[t - 1].clip(.008), -10, 10); ld = np.isfinite(g) & (np.abs(g) >= 2) & ~rep_[t] & (np.nan_to_num(mc[t - 1]) >= 7e8) & (np.nan_to_num(dv[t - 1]) >= 5e6)
    if not ld.any(): continue
    p, w = PI[mi[t]], PW[mi[t]]; x = np.where(ld, g, np.nan).astype("f4"); u = np.flatnonzero((p[:, 0] >= 0) & (np.nan_to_num(mc[t - 1]) >= 7e8) & ~rep_[t] & (dv[t - 1] >= 5e6) & (P_[t - 1] >= 3) & np.isfinite(OC_[t]) & ~(np.abs(g) >= 2)); a = x[p[u]]; v = np.isfinite(a) & (w[u] >= .2); h = v.any(1); u, a, v = u[h], a[h], v[h]
    if not len(u): continue
    aw = np.where(v, w[u] * np.nan_to_num(a), 0); r_ = rep_[t][p[u]].any(1); rows.append(np.column_stack([np.full(len(u), t), u, aw.sum(1), v.sum(1), np.abs(aw).max(1), GAP[t, u] / sd_[t - 1, u].clip(.008), OC_[t, u], mc[t - 1, u], dv[t - 1, u], r_, sd_[t - 1, u]]).astype("f4"))
r = pd.DataFrame(np.vstack(rows), columns="t q sg n top own oc mc dv rep sd".split()); r[["t", "q"]] = r[["t", "q"]].astype("i4"); r["y"] = yr[r.t].astype("i2"); r = r[r.sg.abs() > 1]; r.to_parquet(D / "ra8.parquet"); s = np.sign(r.sg); y = (s * r.oc).clip(-.2, .2); print(len(r), "days", r.t.nunique())
def t_(m): a = tstat(y[m], r.t[m]); return "%+.0f(%.1f) n%d d%d" % (1e4 * a[0], a[1], a[2], a[3])
for lab, u in (("under $100m", r.dv < 1e8), ("$100m+", r.dv >= 1e8), ("0.7-2bn $20m+", (r.mc < 2e9) & r.dv.between(2e7, 1e8))):
    for lo, hi in ((1, 1.5), (1.5, 2.5), (2.5, 4), (4, 99)): b = u & r.sg.abs().between(lo, hi); print(f"{lab:14s} |s| {lo}-{hi}", "long", t_(b & (s > 0)), "| short", t_(b & (s < 0)), "| one or two leaders", t_(b & (r.n <= 2)), "| own gap <.5 sd", t_(b & (s * r.own < .5)), "| 2020+", t_(b & (r.y >= 2020)))
