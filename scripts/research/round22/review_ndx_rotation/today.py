"""The simple form's list from my own prices on two evenings, against the lab's picks.json (MRNA 36, REGN 31, PANW 12, ADP 10, ROP 7, WDAY 5)."""
from engine import *
p = load(); d = p["days"]; tk = p["tk"].astype(str); C = p["C"].astype(float); T, n = C.shape; q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1; f = strengths(C, q); ok = p["M"] & np.isfinite(C); r = np.nan_to_num(C[1:] / C[:-1] - 1); r = np.vstack([np.zeros(n), r]); t0 = int(np.searchsorted(d, np.datetime64("2010-12-20")))
for day in ("2026-12-21", "2026-12-23"):
    t = int(np.searchsorted(d, np.datetime64(day))); w = np.zeros(n)
    for v in SETS["6m"]:
        H = lists(order(f[v], ok, 0, p["MC"], p["co"])[:t + 1], 5, 3, 3, t0)
        for s in range(t - 4, t + 1): g = np.array([np.prod(1 + r[s + 2:t + 1, j]) if j >= 0 else 0 for j in H[s]]); np.add.at(w, H[s][H[s] >= 0], g[H[s] >= 0] / g.sum() / 15)
    o = np.argsort(-w)[:9]; print(day, [(tk[j], round(100 * w[j]), round(100 * float(f["r126"][t, j]))) for j in o if w[j] > .03])
