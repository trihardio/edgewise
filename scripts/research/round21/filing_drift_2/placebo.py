"""Is the move between the first auction and round 20's fill special to the picks? Same months, random names of the band, 2,000 draws; by year; names with and without an opening price; how much of the gain sits in a few names."""
from final import *
e, g = load("qo", "full3"); z = np.load(DD / "ev_qo.npz"); gain = z["gain"].astype("f8"); a = e["a"].astype(int); y = yr[a]; pool = np.isfinite(g) & np.isfinite(gain) & (e["mc"] >= 5e7) & (e["mc"] < 3e8) & (e["hs"] < .015) & (e["px"] >= 2) & (y >= 2016)
R = np.random.default_rng(5)
for th in (.97, .98, .99):
    k = np.flatnonzero(pool & (g > th)); q = a // 21; by = {m: np.flatnonzero(pool & (q == m)) for m in np.unique(q[k])}; cnt = pd.Series(q[k]).value_counts(); o = [np.mean(np.concatenate([gain[R.choice(by[m], min(c, len(by[m])), replace=False)] for m, c in cnt.items()])) for _ in range(2000)]
    d = pd.Series(gain[k]).groupby(a[k]).mean(); print(f">{th} n {len(k)} days {len(d)} gain {gain[k].mean() * 100:.2f}% median {np.median(gain[k]) * 100:.2f}% t by day {d.mean() / d.std() * len(d) ** .5:.1f} | random mean {np.mean(o) * 100:.2f}% best of 2000 {np.max(o) * 100:.2f}% | without the best 2% {np.sort(gain[k])[:-max(1, len(k) // 50)].mean() * 100:.2f}%", {int(w): round(gain[k][y[k] == w].mean() * 100, 1) for w in range(2016, 2027)})
    s = SRC[e["j"][k]] == 1; print("   names with opens", s.sum(), f"{gain[k][s].mean() * 100:.2f}%", "without", (~s).sum(), f"{gain[k][~s].mean() * 100:.2f}%", "| bought at an open", e["opn"][k].mean().round(2))
