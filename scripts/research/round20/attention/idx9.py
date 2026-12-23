"""IDX, attention as an exit from winners. The same 250-day-high and 50-day-high books (every liquid stock with an article, no attention at the entry), leaving under the 20- or 50-day mean, and also:
peak = out when attention rank passes th while the trade is up 20%; fade = out when attention rank falls under th; stay = the mean does not sell while attention rank is above th.
The exit score is known the night before, like the mean. Works for Korea too: idx9.py kr"""
import sys
if len(sys.argv) > 1 and sys.argv[1] == "kr": sys.argv[1] = "none"; import kr1; MK = "kr"; ANN = 246
else: MK = "idx"; ANN = 245
import idx3 as M
from idx3 import np, pd, st, show, log, ME
import idx3
bull = M.br > .5; pick = np.where(np.isfinite(M.A["a3"]) if MK == "idx" else np.isfinite(kr1.A["a3"]), 1., np.nan); A = M.A if MK == "idx" else kr1.A
rng = np.random.default_rng(3); noise = rng.random((M.T, M.N)); has = np.isfinite(pick); run = {}
up = None


def sim2(E, S, x, rg, rule=None, at="a3", th=.9):
    """idx3.sim with one more reason to sell; the reason is folded into the moving average it compares with"""
    base = M.ma[x].copy(); a = A[at]
    if rule == "fade": base = np.where(np.nan_to_num(a, nan=1.) < th, np.inf, base)
    if rule == "stay": base = np.where(np.nan_to_num(a, nan=0.) > th, -np.inf, base)
    if rule == "peak": base = np.where((np.nan_to_num(a, nan=0.) > th) & (M.Cf > 1.2 * pd.DataFrame(M.Cf).shift(10).to_numpy()), np.inf, base)     # up 20% in ten sessions and everybody looking
    old = M.ma[20]; M.ma[20] = base
    try: return M.sim(E & has, noise, 0, S, "ma20", reg=bull if rg else None)
    finally: M.ma[20] = old


for ev in ("new250", "new50"):
    for x in (20, 50):
        for rg in (0, 1): run[ev, x, rg, "none", "", 0] = sim2(M.EV[ev], 10, x, rg); [run.__setitem__((ev, x, rg, r, at, th), sim2(M.EV[ev], 10, x, rg, r, at, th)) for r, ths in (("peak", (.8, .95)), ("fade", (.2, .5)), ("stay", (.8, .95))) for at in ("a3", "a28") for th in ths]
D = pd.DataFrame(run)["2017":]; [log(f"{MK}_exit_att", " ".join(map(str, k)), D[k], ANN) for k in D]; s = D.apply(lambda v: pd.Series(st(v, ANN)))
s = s.T if "sr" in s.index else s; t = s[["sr", "cagr", "dd"]].astype(float).copy(); t.index = pd.MultiIndex.from_tuples(D.columns, names=["ev", "ma", "reg", "rule", "at", "th"]); print(t.groupby(["rule", "at", "th"]).mean().round(2).to_string()); b = t.xs("none", level="rule").droplevel(["at", "th"])
for r in ("peak", "fade", "stay"): q = t.xs(r, level="rule"); d = q.sr - b.sr.reindex(q.index.droplevel(["at", "th"])).to_numpy(); print(r, "beats no attention exit in", f"{(d > 0).sum()} of {len(d)}", "mean Sharpe change", round(d.mean(), 2))
