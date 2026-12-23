"""Tax-Year Rotation: own listed funds only across the turn of the local tax year. Sydney 30 June, London 5 April, New York 31 December. Signal = close before the buying day; buy and sell at closes; measured spread both ways (London with 0.5% stamp duty). -> data/rot_<mkt>.pkl (daily net return of every version)"""
import sys, itertools; mkt = sys.argv[1]; from twin import *
if __name__ == "__main__":
    if mkt == "cef": r, u, C, px = cef()
    elif mkt == "pfd": r, u, C, px = pfd()
    else: import lic_dl as L_; r, u, C, px = yahoo(*((".L", L_.UK, .005) if mkt == "uk" else (".AX", L_.AU, 0.)))
    ye = {"au": (6, 30), "uk": (4, 5)}.get(mkt, (12, 31)); ix = r.index; lr = np.log1p(r).to_numpy("f8"); U_ = u.to_numpy(); Cn = C.ffill().to_numpy("f8"); R_ = r.to_numpy("f8"); A = {}; Tr = []
    mode = sys.argv[2] if len(sys.argv) > 2 else ""; mult = 2. if mode == "c2" else 1.; late = 1 if mode == "d2" else 0; sh = int(mode[2:]) if mode.startswith("sh") else 0
    for sel, K, so, hd in itertools.product(("all", "los125", "los250"), (10, 20), (-13, -8, -3), (15, 25, 35)):
        if sel == "all" and K == 10: continue
        out = np.zeros(len(ix))
        for y in range(2004, 2027):
            e = ix.searchsorted(pd.Timestamp(y, *ye), side="right") + sh; a = e + so + late; b = min(a + hd, len(ix) - 1); s = a - 1 - late
            if s < 260 or a >= len(ix) - 2: continue
            q = np.flatnonzero(U_[s])
            if len(q) < 10: continue
            if sel != "all": f = lr[s - int(sel[3:]):s + 1][:, q].sum(0); q = q[np.argsort(f)[:K]]
            w = np.cumprod(1 + R_[a + 1:b + 1][:, q], 0); c = np.clip(Cn[s, q], 0, .05) * mult; v = (w * (1 - c)).mean(1); v[-1] = (w[-1] * (1 - c) ** 2).mean() if b < len(ix) - 1 or mkt != "cef" else v[-1]; d = np.r_[v[0], v[1:] / v[:-1]] - 1; out[a + 1:b + 1] = d; Tr.append((sel, K, so, hd, y, v[-1] - 1, c.mean()))
        A[(sel, K, so, hd)] = out
    A = pd.DataFrame(A, index=ix); t = pd.DataFrame(Tr, columns="sel K so hd y ret c".split()); A.astype("f4").to_pickle(D / f"rot_{mkt}{mode}.pkl"); t.to_pickle(D / f"rot_{mkt}{mode}_tr.pkl"); T_ = lambda s: s.mean() / s.std() * len(s) ** .5
    print(mkt, mode, A.shape[1], "versions, years", t.y.min(), t.y.max(), "one-way cost %.2f%%" % (100 * t.c.mean()), "| all versions, net a window %.2f%%" % (100 * t.ret.mean())); 
    if not mode:
        g = t.groupby(["sel", "K", "hd", "so"]).ret.agg(["mean", T_, "min"]); print((g["mean"] * 100).round(2).unstack("so").join(g.iloc[:, 1].round(1).unstack("so").add_prefix("t")).to_string())
    m = t.groupby("y").ret.mean(); print("   by year, average version:", " ".join(f"{str(k)[2:]}:{100*v:+.1f}" for k, v in m.items()), "t %.1f" % T_(m))
