"""Books from single facts on the 8-hour table, traded once a day, inverse-volatility weights in dollars, memecoins excluded, several smoothings."""
from grid import *
import sys
G = Grid(24, 100); z = np.load(D/"Y.npz"); nm = (D/"X.txt").read_text().split(); X = np.load(D/"X.npy", mmap_mode="r"); g = z["g"]; m = g % 3 == 0; ii, gg = z["i"][m], g[m]//3
def sig(expr):
    s = np.full((N, G.G), np.nan, np.float32); v = 0
    for n, w in expr.items(): v = v+w*np.asarray(X[:, nm.index(n)])[m]
    s[ii, gg] = v; return s
if __name__ == "__main__":
    one = {"lowvol": {"vol": -1}, "lowmax": {"max30": -1}, "lowlo30": {"lo30": -1}, "old": {"age": 1}, "lowbeta": {"beta_alt": -1}, "btcbeta": {"beta_btc": 1}, "gap168": {"gap168": 1}, "gap336": {"gap336": 1}, "gap24": {"gap24": 1}, "p_r24": {"p_r24": 1}, "p_vol": {"p_vol": -1}, "p_tk168": {"p_tk168": -1}, "tight": {"tight": 1}, "hi7": {"hi7": 1}, "hi30": {"hi30": 1}, "vr7": {"vr7": -1},
           "boring": {"vol": -1, "max30": -1, "lo30": -1, "beta_alt": -1, "age": 1}, "boring+hi": {"vol": -1, "max30": -1, "beta_alt": -1, "hi30": 1, "hi7": 1}, "boring+gap": {"vol": -1, "max30": -1, "beta_alt": -1, "gap168": 1}, "fugap": {"fugap": -1}, "p_r168": {"p_r168": 1}}
    for n, x in one.items():
        s = sig(x)
        for hl in (0, 5): show(G, "scan3", f"{n} hl{hl}", G.ls(s, 15, hl=hl), pr=False)
        show(G, "scan3", f"{n} hl5 equal$", G.ls(s, 15, hl=5, iv=False), pr=False)
