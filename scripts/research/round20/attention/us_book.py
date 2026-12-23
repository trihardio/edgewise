"""US book: past winners whose Wikipedia attention is rising. Long only, equal weight, H overlapping daily tranches, decided on the close of t, traded at the open of t+1, 5 bp a side.
Versions: momentum measure x width x attention measure x share kept x holding time. Returns of every version -> out/us_book.parquet (total) and the same winners without the attention step."""
from us_lib import *
from lib2 import log, yrs, st
r = oo(); u = universe(); u &= np.isfinite(np.load(O / "F_a7.npy")); K = np.flatnonzero(u.any(0)); u = u[:, K]; r = r[:, K]; n = len(K)
R = np.array(ld("R"))[:, K]; lr = np.log1p(np.clip(R, -.95, None)); ro = lambda x, w: pd.DataFrame(x).rolling(w).sum().to_numpy("f4"); r21, r126, r252 = (ro(lr, w) for w in (21, 126, 252)); vol = np.sqrt(ro(lr ** 2, 63) / 63)
P = np.exp(np.cumsum(lr, 0, dtype="f8")); hi = P / pd.DataFrame(P).rolling(252, min_periods=200).max().to_numpy()
rk = lambda x: rank(np.where(u, x, np.nan)); F = {k: rk(np.load(O / f"F_{k}.npy")[:, K]) for k in ("a3", "a28", "yoy28", "acc")}; F["mix"] = (F["a3"] + F["a28"] + F["yoy28"]) / 3; F["a3a28"] = (F["a3"] + F["a28"]) / 2
M = {"m126": rk(r126), "m252_21": rk(r252 - r21), "smooth": rk(r126 / vol), "hi52": rk(hi)}; a = days.searchsorted(pd.Timestamp("2016-07-01")); COST = 5e-4


def weights(s, H):
    """rows = session whose close decides; traded at the next open; each of H tranches is equal weight"""
    w = s.astype("f4"); w /= np.maximum(w.sum(1, keepdims=True), 1); c = np.cumsum(np.vstack([np.zeros((1, n)), w]), 0, dtype="f8"); W = np.zeros_like(w); W[H - 1:] = (c[H:] - c[:-H]) / H; return np.vstack([np.zeros((1, n), "f4"), W[:-1]])


def ret(W, k=1.0):
    """drifted turnover, cost on it"""
    g = (W * r).sum(1); prev = np.vstack([np.zeros((1, n), "f4"), W[:-1] * (1 + r[:-1])]) / (1 + np.r_[0, g[:-1]])[:, None]; t = np.abs(W - prev).sum(1); return pd.Series(g - k * COST * t, days)[a:-1], t[a:].mean()


if __name__ == "__main__":
    B, X = {}, {}; all_ = {H: ret(weights(u, H))[0] for H in (5, 21, 63)}; print("names", int(u[a:].sum(1).mean()), "universe EW sr", round(st(all_[21], 252)["sr"], 2), "cagr", round(st(all_[21], 252)["cagr"], 1))
    for m, x in M.items():
        for q in (.05, .1, .2):
            win = x > 1 - q
            for H in (5, 21, 63):
                b, tb = ret(weights(win, H)); B[f"{m} {q} H{H}"] = b
                for f, y in F.items():
                    z = rank(np.where(win, y, np.nan))
                    for keep in (.33, .2):
                        if q * keep < .015: continue
                        nm = f"{m} {q} {f} {keep} H{H}"; v, tv = ret(weights(z > 1 - keep, H)); X[nm] = v; log("us_win_att", nm, v, 252)
        s = pd.DataFrame({k: st(v, 252) for k, v in X.items() if k.startswith(m + " ")}).T; print(m, "versions", len(s), "median sr", round(s.sr.median(), 2), "cagr", round(s.cagr.median(), 1), "| winners alone median sr", round(np.median([st(v, 252)["sr"] for k, v in B.items() if k.startswith(m + " ")]), 2), "cagr", round(np.median([st(v, 252)["cagr"] for k, v in B.items() if k.startswith(m + " ")]), 1), flush=True)
    D = pd.DataFrame(X); D.to_parquet(ME / "out/us_book.parquet"); pd.DataFrame(B).assign(ALL=all_[21]).to_parquet(ME / "out/us_book_base.parquet")
    ex = pd.Series({k: st(D[k] - B[f"{k.split()[0]} {k.split()[1]} {k.split()[4]}"], 252)["sr"] for k in D}); par = ex.index.str.split(); print("Sharpe of (attention pick minus same winners), by part:")
    for j, nm in ((0, "mom"), (1, "q"), (2, "att"), (3, "keep"), (4, "H")): print(nm, ex.groupby([p[j] for p in par]).median().round(2).to_dict())
    s = D.apply(lambda v: st(v, 252)["sr"]).sort_values(ascending=False); print(s.head(6).round(2).to_dict())
