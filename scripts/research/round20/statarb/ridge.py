"""Walk-forward ridge on the relative-value facts: for each year, fit on earlier years only (last 5 days dropped), predict that year.
Target = hedged forward return over 8/24/72 h in units of the coin's own residual volatility, clipped at 5. Saves pred_ridge<tag>.npz."""
from core import *
import sys
tag = sys.argv[1] if len(sys.argv) > 1 else ""; S = int(tag or 8)
X = np.load(D/f"X{tag}.npy", mmap_mode="r"); nm = (D/f"X{tag}.txt").read_text().split(); z = np.load(D/f"Y{tag}.npz"); Y, g, ii = z["Y"], z["g"], z["i"]
sg = L("se")[ii, g*S//24]; HH = np.array([8, 24, 72]); Yn = np.clip(Y/(sg[:, None]*np.sqrt(HH)), -5, 5); ok = np.isfinite(Yn); Yn = np.nan_to_num(Yn).astype(np.float32); y = YR[g*S]; t = g*S
F = [j for j, n in enumerate(nm) if not n.startswith("m_")]; ms = [nm.index(n) for n in ("m_alt24", "m_alt72", "m_alt720", "m_disp", "m_br")]
def design(a, inter):
    x = np.asarray(X[a]); r = x[:, F]; return np.concatenate([r]+[r*x[:, [m]] for m in ms], 1) if inter else r
out = {}
for inter in (0, 1):
    p = len(F)*(1+inter*len(ms)); years = np.arange(2020, 2027); XX, XY = {}, {}; P = {lam: np.full((len(g), 3), np.nan, np.float32) for lam in (1e2, 1e3, 1e4)}
    for yy in years:
        xx = np.zeros((p, p)); xy = np.zeros((p, 3)); a = np.flatnonzero((y == yy) & (t < np.flatnonzero(YR == yy)[-1]-120))
        for c in range(0, len(a), 40000): b = a[c:c+40000]; q = design(b, inter); xx += q.T@q; xy += (q.T@(Yn[b]*ok[b])).astype(float)
        XX[yy], XY[yy] = xx, xy
    for yy in range(2021, 2027):
        A_ = sum(XX[k] for k in years if k < yy); B_ = sum(XY[k] for k in years if k < yy); a = np.flatnonzero(y == yy)
        for lam in P:
            w = np.linalg.solve(A_+lam*np.eye(p), B_)
            for c in range(0, len(a), 40000): b = a[c:c+40000]; P[lam][b] = design(b, inter)@w
    for lam in P:
        out[f"i{inter}_l{int(lam)}"] = P[lam]; k = y >= 2021
        print(inter, lam, "corr with target by year (24h):", [round(float(np.corrcoef(P[lam][(y == yy) & ok[:, 1], 1], Yn[(y == yy) & ok[:, 1], 1])[0, 1])*100, 2) for yy in range(2021, 2027)], "8h", round(float(np.corrcoef(P[lam][k & ok[:, 0], 0], Yn[k & ok[:, 0], 0])[0, 1])*100, 2), "72h", round(float(np.corrcoef(P[lam][k & ok[:, 2], 2], Yn[k & ok[:, 2], 2])[0, 1])*100, 2))
np.savez(D/f"pred_ridge{tag}.npz", **out)
