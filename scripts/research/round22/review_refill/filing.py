"""Filing Drift, fresh news only (round 22) and Filing Drift at the first auction (round 21, in the accounts), plain and with the IWM hedge."""
from us_lots import *

R = B.panel()
R1 = np.ascontiguousarray(np.vstack([R, np.zeros((PAD, R.shape[1]), "f4")]))
idle1 = np.r_[TB, np.zeros(PAD)]
z = np.load(R22 / "review_us_books_2/data/fd1.npz")
E = {k[4:]: z[k] for k in z.files if k.startswith("l_E_")}
sh = B.sh


def version(q, keep):
    b_, c, H, n = B.VER[q]
    k = np.flatnonzero(E["ok"] & keep & (E["sc"] > c) & (E["mc"] >= B.BANDS[b_][0]) & (E["mc"] < B.BANDS[b_][1]))
    k = k[np.lexsort((-E["sc"][k], E["i"][k]))]
    eo, hc = E["eo"][k] * 1.001, E["hc"][k]
    t, r, v = lots(R1, E["i"][k], E["j"][k], eo, hc, H, n, idle1)
    return dict(i=E["i"][k][t], j=E["j"][k][t], eo=eo[t], hc=hc[t], H=np.full(len(t), H), w=np.full(len(t), 1 / n)), r, v


def add(sets):
    return {k: np.concatenate([s[k] for s in sets]) for k in sets[0]}


# the engine against the reviewer's simulator, one version alone
s, r, v = version(B.SIMPLE, np.ones(len(E["i"]), bool))
r1, v1 = one(s, R, TB)
print("one version: largest daily gap to the reviewer's simulator", float(np.abs(r - r1).max()), "cash short on", one.short, "days")
G = {}
for lim in (99, 2, 3, 4, 6, 11):
    G[lim] = [version(q, E["age"] < lim) for q in range(54)]
Ms, Is = ({L: np.array([g[a] for g in G[L]]) for L in G} for a in (1, 2))
YS = range(2015, 2027)


def chosen(limits):
    C = {}
    for Y in YS:
        p = (yr >= 2014) & (yr < Y)
        best = max(limits, key=lambda L: sh(Ms[L][np.argsort([-sh(m[p]) for m in Ms[L]])[:5]][:, p].mean(0)))
        C[Y] = (best, np.argsort([-sh(m[p]) for m in Ms[best]])[:5])
    return C


for name, limits, old, file in (("fresh news", (99, 2, 3, 4, 6, 11), "l_hL", "filing_drift_fresh"), ("as on paper", (99,), "l_h0", "filing_drift_paper")):
    C = chosen(limits)
    print("\n==", name, {Y: c[0] for Y, c in C.items()})
    r0, v0 = (np.zeros(T) for _ in range(2))
    year, S = np.zeros(T), []
    for Y, (L, k) in C.items():
        m = yr == Y
        r0[m], v0[m] = Ms[L][k][:, m].mean(0), Is[L][k][:, m].mean(0)
        year[m] = pots(pd.DataFrame(Ms[L][k][:, m].T, DAYS[m])).to_numpy()
        for q in k:
            s = G[L][q][0]
            u = yr[s["i"]] == Y
            S.append({a: b[u] for a, b in s.items()} | {"w": s["w"][u] / 5})
    r1, v1 = one(add(S), R, TB)
    report("plain", r0, r1, None, year, file=file)
    h0, h1, hy = B.hedged(r0, v0), B.hedged(r1, v1), B.hedged(year, v0)
    print("   hedged as delivered, gap to the reviewer's file", float(np.abs(h0[0] - z[old])[yr >= 2016].max()), "| hedge form by year", h0[2], h1[2])
    report("hedged", h0[0], h1[0], None, hy[0], file=file + "_hedged")
