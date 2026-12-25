"""Big Money Lean as it runs: 486 versions, the 20 best by Sharpe averaged each half year (my own ranks), then both claims' chains."""
from lib23 import *
s0 = days.get_loc(pd.Timestamp("2023-10-15")); f = {e: L.facts(e) for e in "BG"}; sig = {q: L.rk(f["B"][q] + f["G"][q]) for q in f["B"]}; V, R = {}, {}
for q in sig:
    for c in (.1, .2, .3):
        for b in (0, .1, .2):
            for h in (1, 3, 7):
                w = L.book(sig[q], c, b, h, s0); V[q, c, b, h] = w.astype("float32"); d = np.abs(np.diff(w, axis=0, prepend=np.zeros((1, k))))
                for sg in (1, -1): R[sg, q, c, b, h] = sg * (w * (R1 - F)).sum(1) - (d * COST).sum(1)
R = pd.DataFrame(R, days); W = np.zeros((n, k)); first = pd.Timestamp("2023-11-15")
pts = [t for t in pd.date_range("2024-01-01", days[-1], freq="MS") if t.month in (1, 7)]; W[s0:days.get_loc(pts[0])] = W0["BG"][s0:days.get_loc(pts[0])]
for a, z in zip(pts, pts[1:] + [days[-1] + pd.Timedelta(days=1)]):
    p = R[(R.index >= days[s0]) & (R.index < a - pd.Timedelta(days=1))]; top = (p.mean() / p.std()).nlargest(20).index; m = (days >= a) & (days < z)
    W[m] = sum(v[0] * V[tuple(v[1:])][m] for v in top) / 20; print(a.date(), "follow", sum(v[0] == 1 for v in top), end="; ")
np.save(ME / "data/w_bml_pick.npy", W.astype("float32"))
