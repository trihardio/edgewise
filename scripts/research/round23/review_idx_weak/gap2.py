"""Claim 2: where my 128 wishes and the lab's part."""
from recov import *
LB = RR / "round23/idx_weak"; mean = np.load(LB / "data/rec_mean.npy", mmap_mode="r"); aw = np.load(LB / "data/rec_aw.npy", mmap_mode="r"); zz = z; print("lab arrays", mean.shape, aw.shape, float(np.nanmax(mean[-300:])))
off = mean.shape[0] - T; ml = np.asarray(mean[off:] if off >= 0 else np.vstack([np.zeros((-off, N)), mean]), "float64"); al = np.asarray(aw[off:] if off >= 0 else np.vstack([np.zeros((-off, N)), aw]), "float64"); wm = np.load(W / "data/rec_w.npy").astype(float)
show("lab wishes, my account", account(ml)); show("lab as written, my account held", account(al, hold=True, cap=1.)); show("my wishes, my account", account(wm))
M = {v: voter(v) for v in VER}; b = d >= "2013"; print("exposure lab", ml[b].sum(1).mean().round(3), "mine", wm[b].sum(1).mean().round(3), "overlap", (np.minimum(ml, wm)[b].sum() / np.maximum(ml, wm)[b].sum()).round(3))
for i, nm in enumerate(("W", "H", "weak", "slots", "exit", "strength")):
    for x in sorted({v[i] for v in VER}, key=str): show(f"  {nm} {x}", account(sum(M[v] for v in VER if v[i] == x) / 64 if len({v[i] for v in VER}) == 2 else sum(M[v] for v in VER if v[i] == x) / 32))
g = (ml - wm)[b].sum(1); s = pd.Series(ml[b].sum(1), d[b]) , pd.Series(wm[b].sum(1), d[b]); print("exposure by year lab", s[0].groupby(s[0].index.year).mean().round(2).tolist()); print("exposure by year mine", s[1].groupby(s[1].index.year).mean().round(2).tolist())
