"""The lab's own scores (data/scores.npz) in my simulator, then the same with fills only on days with a printed price."""
from book import *
L = H0 / "../us_fundamentals/data"; e = np.load(L / "evt2.npz"); GR = np.load(L / "scores.npz")["grand"]; j, a, mc, px, hsc, dv = (e[k] for k in ("j", "a", "mc", "px", "hsc", "dv")); a = a.astype(int)
P = np.load(R19 / "P.npy", mmap_mode="r"); DV = np.load(R19 / "DV.npy", mmap_mode="r")
use = np.flatnonzero((GR > .97) & (mc >= 5e7) & (mc < 2e9) & (hsc < .015) & (px >= 2) & (a + 1 < T)); pr = np.array([[np.isfinite(P[min(a[k] + b, T - 1), j[k]]) for b in (1, 2, 3)] for k in use]); v0 = np.array([DV[a[k] + 1, j[k]] == 0 for k in use]); wait = np.where(pr[:, 0], 1, np.where(pr[:, 1], 2, np.where(pr[:, 2], 3, 0))); W = np.zeros(len(a), int); W[use] = wait; Z = np.zeros(len(a), bool); Z[use] = v0
BANDS = {"50-300": (5e7, 3e8), "50-1000": (5e7, 1e9), "300-2000": (3e8, 2e9)}
def grid(R, sc, i, ok, hc=hsc, cost=1., idle=TB, start="2014-01-01"):
    G, nm = [], []
    for b, (lo, hi) in BANDS.items():
        for cut in (.97, .98, .99):
            q = np.flatnonzero((sc > cut) & (mc >= lo) & (mc < hi) & (hsc < .015) & (px >= 2) & ok & (i < T))
            for H in (10, 21, 42):
                for n in (10, 20): G.append(book(R, j[q], i[q], sc[q], (hc[q] + .0005) * cost, H, n, idle=idle, start=start)[0]); nm.append((b, cut, H, n))
    return np.array(G), nm
def chain(G, nm, top=5):
    o = np.zeros(T); C = {}
    for Y in range(2016, 2028):
        h = G[:, (yr >= 2014) & (yr < Y)]; t = np.argsort(-h.mean(1) / h.std(1))[:top]; C[Y] = [nm[k] for k in t]
        if Y < 2027: o[yr == Y] = G[t][:, yr == Y].mean(0)
    return o, C
if __name__ == "__main__":
    R = panel(); s = (mc[use] < 3e8) & (GR[use] > .98); yh = SRC[j[use]] == 1; print("lab picks > .98 $50-300m", s.sum(), "no printed price on the fill day", (s & (wait != 1)).sum(), "of them Yahoo", (s & (wait != 1) & yh).sum(), "none in 3 days", (s & (wait == 0)).sum(), "zero volume on a Yahoo fill day", (s & v0).sum())
    f = lambda i0, r: np.prod(1 + R[i0 + 1:i0 + 22, r], 0) - 1
    for nm_, w in (("printed on the day", wait == 1), ("printed 1-2 days later", wait > 1), ("no print in 3 days", wait == 0)):
        k = use[s & w]; print(nm_, len(k), "21 sessions from the lab's fill %", round(100 * np.mean([f(a[x] + 1, j[x]) for x in k]), 2) if len(k) else "", "from the first real print %", round(100 * np.mean([f(a[x] + W[x], j[x]) for x in k]), 2) if len(k) else "")
    lab = pd.read_csv(H0 / "../us_fundamentals/returns_filing_drift.csv"); l = pd.Series(lab.ret.values, pd.to_datetime(lab.date)).reindex(pd.to_datetime(days)).fillna(0).values; m = yr >= 2016
    G, nm = grid(R, GR, a + 1, np.ones(len(a), bool)); r0, C = chain(G, nm); show("lab scores, lab fills, my simulator", r0); print("corr with the lab csv", np.corrcoef(r0[m], l[m])[0, 1].round(4)); show("  simple .98 H21 n20", G[nm.index(("50-300", .98, 21, 20))])
    G2, nm = grid(R, GR, a + W, W > 0); r1, C2 = chain(G2, nm); show("lab scores, fills on printed prices only", r1); show("  simple .98 H21 n20", G2[nm.index(("50-300", .98, 21, 20))]); print("2027:", C2[2027]); print("positive", (G2[:, yr >= 2014].sum(1) > 0).sum())
    G3, _ = grid(R, GR, a + W, W == 1); show("lab scores, skip when no print on the day", chain(G3, nm)[0]); np.savez("data/cmp.npz", r0=r0, r1=r1, G2=G2, nm=np.array([str(x) for x in nm]))
