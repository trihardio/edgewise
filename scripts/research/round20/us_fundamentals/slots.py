"""Few slots: rolling choice among 3, 5, 7 and 10 names, and a fill at the open of the next session."""
from final import *
G, nm_ = [], []
for th in (.97, .98, .99):
    k = picks(GR, "50-300m", th)
    for H in (10, 21, 42):
        for n in (3, 5, 7, 10): r, inv, tr = book(k, GR, H, n, idle=tbill()); G.append(r); nm_.append(f">{th} H{H} n{n}")
G = np.array(G); print("versions", len(G), "positive", int((G[:, yr >= 2014].sum(1) > 0).sum()))
for by in ("sh", "gr"):
    for top in (1, 5): r, ch = roll(G, nm_, by, top); full(r, f"few slots {by} top{top}"); print("   ", {y: v[0] for y, v in ch.items()})
