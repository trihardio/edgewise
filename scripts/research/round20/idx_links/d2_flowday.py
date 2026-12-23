"""Foreign selling on the day an index switches (MSCI: last session of Feb/May/Aug/Nov list; FTSE: third Friday of Mar/Jun/Sep/Dec). Buy the next open. Same rule on ordinary days as control."""
from ln import *
z = np.load(D / "flow.npz"); ds, fn, val = z["ds"], z["fn"], z["val"]; p = load("2020-01-02"); idx = p["idx"]; T, N = p["Cf"].shape; C, O, tk, v20, U = (p[k] for k in ("Cf", "O", "tick", "v20", "U")); pv = np.vstack([np.full((1, N), np.nan, "float32"), v20[:-1]])
def third_fri(y, q): d = pd.Timestamp(y, q, 1); return d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
ms = pd.read_csv(ME.parents[3] / "data/results/research/idx_round13/w3_events/msci_events.csv", parse_dates=["effective"]).effective.unique(); at = lambda L: np.isin(np.arange(T), [idx.searchsorted(d, "right") - 1 for d in L if idx[0] <= d <= idx[-1]])
MS = at(ms); FT = at([third_fri(y, q) for y in range(2020, 2027) for q in (3, 6, 9, 12)]); days = dict(msci=MS, ftse=FT, ordinary=~(MS | FT)); s = fn / pv; sp = val / pv
F = {}
for h in (1, 3, 5, 10, 20): f = np.full((T, N), np.nan, "float32"); f[:-h] = C[h:] / C[:-h] - 1; F[f"c{h}"] = f - np.nanmean(np.where(U, f, np.nan), 1)[:, None]
g = fwd(p, 5); F["o5"] = g - np.nanmean(np.where(U, g, np.nan), 1)[:, None]; g = fwd(p, 20); F["o20"] = g - np.nanmean(np.where(U, g, np.nan), 1)[:, None]; n = 0
for lab, q in (("sell >20% of a day", s < -.2), ("sell >50%", s < -.5), ("sell >50% and close weak", (s < -.5) & (ds < -.01)), ("buy >20%", s > .2), ("buy >50%", s > .5), ("buy >50% close strong", (s > .5) & (ds > .01)), ("turnover >3x, close weak", (sp > 3) & (ds < -.01)), ("turnover >3x, close strong", (sp > 3) & (ds > .01))):
    for k, d in days.items():
        m = q & U & (v20 >= 2e9) & d[:, None]; n += 1
        if m.sum() < 15: continue
        t = lambda A: (lambda u: np.nanmean(u) / np.nanstd(u) * len(u) ** .5)(np.array([np.nanmean(A[i, m[i]]) for i in np.where(m.any(1))[0]]))
        print(f"{lab:<27}{k:<9} n{m.sum():>5} d{m.any(1).sum():>4} cost {100 * np.nanmean((.004 + 2 * tk)[m]):.1f}", " ".join(f"{a} {100 * np.nanmean(A[m]):+.1f}(t{t(A):+.1f})" for a, A in F.items()), flush=True)
log("d2_flowday", n, "foreign flow on index days against ordinary days")
