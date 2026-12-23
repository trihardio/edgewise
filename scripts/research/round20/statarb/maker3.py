from maker import *
P = np.load(D/"pred_ridge.npz"); z = np.load(D/"Y.npz"); ii, gg = z["i"].astype(int), z["g"]; G = Grid(8, 100); LO, HI = windows(G, 8); W = neutral(G, put(G, P["i1_l10000"][:, 2], ii, gg))
for eps in (0, .0002, .0005, .001, .002, .004): showm(G, "maker3", f"y72 hl0 off50 through {eps*1e4:.0f}bp", W, LO, HI, off=.005, eps=eps)
