"""Slot book on the walk-forward forecasts: K funds, swap a holding only when a candidate's forecast beats it by `th`. Real drifting money, costs per side
= 0.05% + half the fund's own estimated spread. fill "O": next open, "C": next close. Returns daily series 2003 on."""
import sys
from cef_map import *
G = pd.read_pickle(yh.H / "cef_pred.pkl"); PR, SP = G["P"], G["sp"].fillna(.004).to_numpy(); idx = C.index; s0 = idx.searchsorted(pd.Timestamp("2003-01-02")); ro = (A / (O * A / C) - 1).clip(-.2, .2).fillna(0).to_numpy(); Rr = r.fillna(0).to_numpy(); on = (1 + Rr) / (1 + ro) - 1
okv = ok.to_numpy(); live = A.notna().to_numpy(); m = Rr.shape[1]; SPY = yh.get("SPY", "us").adj.reindex(idx).ffill().pct_change(fill_method=None).fillna(0); AVG = r.where(ok.shift(2, fill_value=False)).mean(axis=1).fillna(0)
def book(p, K=10, th=.005, fill="C", kc=1., maxswap=99, sig=None, cash=0., ids=False):
    M = (PR[p] if sig is None else sig).where(ok).to_numpy(); cost = kc * (.0005 + SP / 2); w = np.zeros(m); out = np.zeros(len(idx)); tn = 0.; W = []
    for t in range(s0, len(idx) - 1):
        f = M[t]; held = np.where(w > 0)[0]; cand = np.where(np.isfinite(f) & (w == 0))[0]; cand = cand[np.argsort(-f[cand])]; sell, buy = [], []; h = sorted(held, key=lambda j: f[j] if np.isfinite(f[j]) else -9); free = K - len(h); c = 0
        while free > 0 and c < len(cand): buy.append(cand[c]); c += 1; free -= 1
        for j in h[:maxswap]:
            if c >= len(cand): break
            if (f[j] if np.isfinite(f[j]) else -9) + th < f[cand[c]]: sell.append(j); buy.append(cand[c]); c += 1
            else: break
        e = t + 1; v0 = w.sum() if w.sum() > 0 else 1.; a1, a2 = (on, ro) if fill == "O" else (Rr, None); csh = 0. if held.size else 1.
        w = w * (1 + a1[e]); x = w[sell].sum(); csh += (w[sell] * (1 - cost[t, sell])).sum(); tn += x; w[sell] = 0
        if buy: w[buy] += csh / len(buy) * (1 - cost[t, buy]); csh = 0
        if a2 is not None: w = w * (1 + a2[e])
        out[e] = (w.sum() + csh) / v0 - 1
        if ids: W.append((idx[e], w.copy() / w.sum()))
    x = pd.Series(out, idx)["2003-01-06":]; x.attrs = {}; return (x, tn, W) if ids else (x, tn)
def stat(x): e = (1 + x).cumprod(); return x.mean() / x.std() * 252 ** .5, 100 * (e.iloc[-1] ** (252 / len(x)) - 1), 100 * (1 - e / e.cummax()).max()
def yrs(x): return " ".join(f"{str(a)[2:]}:{100 * ((1 + v).prod() - 1):+.0f}" for a, v in x.groupby(x.index.year))
if __name__ == "__main__":
    for n, x in (("SPY", SPY["2003-01-06":]), ("average fund", AVG["2003-01-06":])): print(n, "sr %.2f cagr %.1f dd %.1f" % stat(x), yrs(x))
    B = {}
    for p in ("C5", "C10"):
        for fill in "OC":
            q_ = p if fill == "C" else p.replace("C", "O")
            for K in (5, 10, 20, 30):
                for th in (0., .0025, .005, .0075, .01, .015): x, tn = book(q_, K, th, fill); B[(q_, fill, K, th)] = x
    B = pd.DataFrame(B); B.to_pickle(yh.H / "cef_grid.pkl"); S = pd.DataFrame({c: stat(B[c]) for c in B}, index=["sr", "cagr", "dd"]).T; print(S.cagr.unstack().round(1).to_string()); print(S.sr.unstack().round(2).to_string())
