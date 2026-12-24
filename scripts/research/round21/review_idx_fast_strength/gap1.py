"""Where the gap to the lab comes from: lab targets in my account, then each half swapped, then lab arrays inside my voters."""
from base import *
D = load(); F = Fast(D); NP = ME.parents[1] / "round20/idx_improve/data/np"; LI = pd.DatetimeIndex(np.load(NP / "idx.npy")); LC = [str(c)[4:] for c in np.load(NP / "cols.npy")]; nm = [str(x) for x in D["names"]]; at = {c: k for k, c in enumerate(nm)}
cj = np.array([at.get(c, -1) for c in LC]); ti = F.days.get_indexer(LI); print("lab days missing in mine", (ti < 0).sum(), "names missing", (cj < 0).sum(), "my days not in lab since 2010", (~F.days[F.days >= "2010"].isin(LI)).sum())
def put(a, fill=0.):
    o = np.full((F.T, F.N), fill, "float32"); a = np.asarray(a); i = np.where(ti >= 0)[0]; j = np.where(cj >= 0)[0]; o[np.ix_(ti[i], cj[j])] = a[np.ix_(i, j)]; return o
def ld(p): return put(np.nan_to_num(np.load(p, mmap_mode="r")))
if __name__ == "__main__":
    LW, LP = np.minimum(ld(R20 / "labfix/data/W_1gfix.npy"), .1), ld(LAB / "data/W_plus.npy"); LV = ld(LAB / "data/V_fast.npy"); LF = F.fin(LV)
    VB = np.minimum(np.load(R20 / "data/final_W.npz")["W"].astype("float64"), .10); FW = np.load(ME / "data/FW.npy").astype("float64")
    for n, W in (("lab Vote Book, my account", LW), ("lab Plus, my account", LP), ("lab fast alone, my account", LF), ("my Plus on lab VB + lab fast", F.plus(LW, LF)), ("lab VB + my fast", F.plus(LW, FW)), ("my VB + lab fast", F.plus(VB, LF)), ("clocks only, lab VB", F.plus(LW, FW, shares=(0,)))): show(n, F.run(W)["ret"], F)
