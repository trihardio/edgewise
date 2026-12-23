"""The walk-forward relative-value score traded only with resting orders far from the price, 8-hour orders, 0.02% fee, unfilled = not traded."""
from maker import *
P = np.load(D/"pred_ridge.npz"); z = np.load(D/"Y.npz"); ii, gg = z["i"].astype(int), z["g"]
for top in (100, 50):
    G = Grid(8, top); LO, HI = windows(G, 8)
    for h in (1, 2):
        W0 = neutral(G, put(G, P["i1_l10000"][:, h], ii, gg))
        for hl in (0, 2):
            W = pd.DataFrame(W0.T).ewm(halflife=hl, adjust=False).mean().to_numpy(np.float32).T*G.U if hl else W0
            for off in (.005, .01, .02, .03): showm(G, "maker2", f"U{top} y{(8,24,72)[h]} hl{hl} off{off*1e4:.0f}", W, LO, HI, off=off, eps=.001)
