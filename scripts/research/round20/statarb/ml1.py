from book import *
import sys
P = np.load(D/"pred_ridge.npz"); z = np.load(D/"Y.npz"); ii, gg = z["i"].astype(int), z["g"]
for S in (8, 24):
    G = Grid(S, 100)
    for v in ("i0_l1000", "i1_l10000"):
        for h in (0, 1, 2):
            s = put(G, P[v][:, h], ii, gg, S//8); W0 = neutral(G, s)
            for hl in (0, 2, 6, 15): W = pd.DataFrame(W0.T).ewm(halflife=hl, adjust=False).mean().to_numpy(np.float32).T*G.U if hl else W0; show(G, "ridge1", f"S{S} {v} y{(8,24,72)[h]} hl{hl}", W, 2021, pr=False)
