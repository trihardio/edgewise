"""First look: shapes, who is SEC-priced, who died, how often they print."""
import numpy as np, sys; from pathlib import Path
RS = Path(__file__).resolve().parents[2]; F = RS / "round19/us_factory/data"
z = np.load(F / "meta.npz"); days, ciks, LAST, SRC, END = (z[k] for k in ("days", "ciks", "LAST", "SRC", "END")); T, N = len(days), len(ciks); yr = days.astype("datetime64[Y]").astype(int) + 1970
print(T, N, days[0], days[-1], "src x end", [[int(((SRC == s) & (END == e)).sum()) for e in (0, 1, 2)] for s in (0, 1)])
for s in (0, 1): print("src", s, "last print year", dict(zip(*[x.tolist() for x in np.unique(yr[LAST[SRC == s]], return_counts=True)])))
MC = np.load(F / "MC.npy", mmap_mode="r"); P = np.load(F / "P.npy", mmap_mode="r"); print(MC.shape, P.shape, MC.flags.f_contiguous)
o = {}
for q in range(0, N, 1000):
    p = np.isfinite(P[:, q:q + 1000]); m = np.array(MC[:, q:q + 1000]); i = np.arange(T)[:, None]; first = np.where(p.any(0), p.argmax(0), T); al = (i >= first) & (i <= LAST[q:q + 1000]); band = al & (m >= 5e7) & (m < 2e9)
    for y in range(2012, 2027, 2):
        w = yr == y
        for s in (0, 1): c = SRC[q:q + 1000] == s; k = o.setdefault((y, s), np.zeros(5)); k += [al[w][:, c].sum(), (al & p)[w][:, c].sum(), (al & np.isfinite(m))[w][:, c].sum(), band[w][:, c].sum(), (band & p)[w][:, c].sum()]
for k, v in o.items(): print(k, "alive days", int(v[0]), "print share %.2f mc share %.2f | in band, print share %.2f" % (v[1] / v[0], v[2] / v[0], v[4] / max(v[3], 1)), "band days", int(v[3]))
for f in ("round20/us_fundamentals/data/ev.npz", "round20/us_fundamentals/data/evt.npz", "round20/us_fundamentals/data/evt2.npz", "round21/filing_drift_2/data/ev_qo.npz", "round21/filing_drift_2/data/sc_qo_full3.npz", "round20/review_us_fundamentals/data/evL_a.npz", "round21/review_filing_drift_2/data/ev.npz"):
    q = np.load(RS / f, allow_pickle=True); print(f, {k: q[k].shape for k in list(q.files)[:10]}, len(q.files))
