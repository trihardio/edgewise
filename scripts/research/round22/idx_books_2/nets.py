"""Neural score on the repaired table: the five net sets that lab idx_dead refitted on repaired prices (each the mean rank of six yearly walk-forward nets). -> data/new/net.npy; old = the nets of round 19 as the vote book uses them."""
from eng import *
import shutil
s = D("new"); Q = ME.parent / "idx_dead/data/mirror/new/scripts/research/round19/review_ml_idx/data"; q = np.load(Q / "panel.npz"); f = np.load(Q / "facts.npz"); fi, fj = f["i"], f["j"]
at = {n: k for k, n in enumerate(s.names)}; a = s.days.get_indexer(pd.DatetimeIndex(q["days"]))[fi]; b = np.array([at.get(str(c), -1) for c in q["names"]])[fj]; tot = np.zeros((s.T, s.N), "float32")
for g in "pqrsu":
    X = np.load(Q / f"pred_{g}.npy", mmap_mode="r"); one = 0
    for k in range(6):
        v = np.asarray(X[k]); m = (a >= 0) & (b >= 0) & np.isfinite(v); o = np.full((s.T, s.N), np.nan, "float32"); o[a[m], b[m]] = v[m]; tot += pd.DataFrame(o).rank(axis=1, pct=True).to_numpy("float32") / 30
np.save(ME / "data/new/net.npy", tot); shutil.copy(RR / "round20/review_idx_improve/data/net_lab.npy", ME / "data/old/net.npy")
y = s.yr; print("scored names a day", {int(Y): int(np.isfinite(tot[y == Y]).sum(1).mean()) for Y in range(2008, 2027, 2)}); o = np.load(ME / "data/old/net.npy", mmap_mode="r")[:s.T]; k = np.isfinite(o) & np.isfinite(tot); print("corr with old net", np.corrcoef(o[k], tot[k])[0, 1].round(3))
