"""Slow neutral books: low risk, peer momentum, carry, and sums of them, daily decisions, taker costs, memecoins out."""
from book import *
z = np.load(D/"Y.npz"); nm = (D/"X.txt").read_text().split(); X = np.load(D/"X.npy", mmap_mode="r"); ii, gg = z["i"].astype(int), z["g"]; f = lambda n: np.asarray(X[:, nm.index(n)])
risk = -f("vol")-f("max30")+f("beta_btc"); pm = f("p_r168")+f("p_r336")+.5*f("p_r72"); car = -f("fu168")-f("fu72"); cat = f("hi30"); gap = f("gap168")+f("gap72"); mom = f("r336")+f("r168")+f("r720"); flow = f("tk72")+f("tk168")
C_ = {"risk": risk, "max30": -f("max30"), "vol": -f("vol"), "peermom": pm, "carry": car, "hi30": cat, "gap": gap, "mom": mom, "flow": flow}
def zc(x): return x/np.std(x)
if __name__ == "__main__":
    for top in (60, 100):
        G = Grid(24, top); ok = lambda s: put(G, s, ii, gg, 3)
        sets = {k: zc(v) for k, v in C_.items()}; sets |= {"risk+pm": zc(risk)+zc(pm), "risk+pm+carry": zc(risk)+zc(pm)+zc(car), "risk+pm+hi30": zc(risk)+zc(pm)+zc(cat), "risk+gap+pm": zc(risk)+zc(pm)+zc(gap), "pm+gap": zc(pm)+zc(gap), "risk+pm+carry+flow": zc(risk)+zc(pm)+zc(car)+zc(flow), "pm+flow": zc(pm)+zc(flow)}
        for n, s in sets.items():
            W0 = neutral(G, ok(s))
            for hl in (1, 4, 10): show(G, "scan4", f"U{top} {n} hl{hl}", pd.DataFrame(W0.T).ewm(halflife=hl, adjust=False).mean().to_numpy(np.float32).T*G.U, 2020, pr=False)
