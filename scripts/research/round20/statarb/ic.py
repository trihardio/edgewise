"""Rank correlation of each fact with the hedged forward return (8, 24, 72 h), mean over grid steps, t from daily means, and by year."""
from core import *
import sys
tag = sys.argv[1] if len(sys.argv) > 1 else ""; S = int(tag or 8)
X = np.load(D/f"X{tag}.npy", mmap_mode="r"); nm = (D/f"X{tag}.txt").read_text().split(); z = np.load(D/f"Y{tag}.npz"); Y, g = z["Y"], z["g"]
st_ = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); en = np.r_[st_[1:], len(g)]; d = g[st_]*S//24; rows = []
YR_ = [pd.Series(Y[:, h]).groupby(g).rank(pct=True).fillna(.5).to_numpy(np.float32)-.5 for h in range(3)]
cnt = en-st_
def corr(x, y):
    s = lambda v: np.add.reduceat(v.astype(np.float64), st_)
    mx, my = s(x)/cnt, s(y)/cnt; return (s(x*y)/cnt-mx*my)/np.sqrt(np.maximum((s(x*x)/cnt-mx**2)*(s(y*y)/cnt-my**2), 1e-12))
for j, n in enumerate(nm):
    if n.startswith("m_"): continue
    x = np.asarray(X[:, j])
    for h in range(3):
        c = pd.Series(corr(x, YR_[h])).groupby(d).mean(); yr = c.groupby(DYR[c.index]).mean(); rows.append((n, (8, 24, 72)[h], c.mean()*100, c.mean()/c.std()*np.sqrt(len(c)/(1, 1, 3)[h]), " ".join(f"{v*100:.1f}" for v in yr)))
R_ = pd.DataFrame(rows, columns="fact h ic t years".split()); R_.to_csv(D/f"ic{tag}.csv", index=False)
p = R_.pivot(index="fact", columns="h", values=["ic", "t"]).round(1); p["y24"] = R_[R_.h == 24].set_index("fact").years; p = p.reindex(p[("t", 24)].abs().sort_values(ascending=False).index); print(p.head(int(sys.argv[2]) if len(sys.argv) > 2 else 38).to_string(header=False))
