"""Why my rebuild (39.4%) is above the lab's 36.6%: change one thing at a time towards the lab's code. Also the Sharpe over bills for the headline."""
import engine; from engine import *
import pandas as pd
p = load(); d = p["days"]; tk = p["tk"].astype(str); C = p["C"].astype(float); T, n = C.shape; q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1; i0 = np.searchsorted(d, np.datetime64("2014-01-01")); DK = d[i0:]; QK = q[i0:]
bil = pd.read_parquet(D / "data/yh/BIL.parquet").adj_close.reindex(pd.DatetimeIndex(d)).ffill().pct_change().fillna(0).values[i0:]
lab = pd.read_csv(D.parent / "ndx_rotation/returns_strongest_few.csv").iloc[:, 1].values
def show(nm, r): s = stat(DK, r); print(f"{nm:52s} {s['cagr']}% sharpe over bills {(r - bil).mean() / r.std() * 252 ** .5:.3f} dd {s['dd']} corr with lab {np.corrcoef(r[:len(lab)], lab)[0, 1]:.4f} {s['years']}", flush=True)
R = np.load(D / "data/grid.npz")["R"]; show("mine", chain(R, d)[1]); show("mine with SPCX-free lab file alongside", pd.read_csv(D / "returns_strongest_few_corrected.csv").iloc[:, 1].reindex(range(len(DK))).fillna(0).values)
f = strengths(C, q); w0 = engine.weights
def capw(H, wt, MC, n):
    W = w0(H, wt, MC, n).astype(float); N = H.shape[1]; cap = max(.25, 1.5 / N)
    for _ in range(5):
        o = W > cap + 1e-9; rest = np.where((W > 0) & ~o, W, 0); s = rest.sum(1, keepdims=True); W = np.where(o.any(1, keepdims=True) & (s > 0), np.where(o, cap, rest / np.maximum(s, 1e-12) * (1 - cap * o.sum(1, keepdims=True))), W)
    return W.astype(np.float32)
engine.weights = capw; show("+ no name above half a list (lab's limit)", chain(run(p, f=f)[0], d)[1])
m = np.where(p["M"], p["MC"], np.nan); med = np.nanmedian(np.where(np.isfinite(m).any(1, keepdims=True), m, 1.0), 1); p["MC"] = p["MC"].copy(); p["MC"][:, tk == "GOOGL"] = med[:, None]; y = d.astype("datetime64[Y]").astype(int) + 1970; j = np.flatnonzero(tk == "AVGO"); p["MC"][np.ix_(y >= 2018, j)] = med[y >= 2018][:, None]
show("+ GOOGL and AVGO at the median value, as in the lab", chain(run(p, f=f)[0], d)[1])
r = np.full_like(C, np.nan); r[1:] = C[1:] / C[:-1] - 1; v = np.sqrt(np.maximum(rmean(r * r, 252, 200) - rmean(r, 252, 200) ** 2, 1e-12)); f["sr252"] = np.log1p(f["r252_21"]) / v; X = np.log(C); f["hi252"] = X - pd.DataFrame(X).rolling(252, min_periods=126).max().values
S = {"6m": SETS["6m"], "12m": ("r252_21", "sr252", "rm252"), "all": (*SETS["6m"], "r252_21", "sr252", "rm252", "hi252")}; X, inf = run(p, f=f, sets=S); x = chain(X, d)[1]; show("+ the lab's votes (all but the industry one)", x)
