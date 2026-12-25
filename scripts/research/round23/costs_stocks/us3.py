"""Filing Drift fresh news: what the closing auction saves. Sales (and buys moved from the open to the close) pay commission plus what auc.py measured, not half a spread. Blend of five versions (portfolio book) and the live simple form."""
from usfd import *; import us2, glob
R, E = load(); m = yr >= 2016; a = np.load(MY / "data/fd_orders_1.npy"); k = np.flatnonzero(E["ok"] & (E["age"] < 3) & (E["sc"] > .98) & (E["mc"] >= 5e7) & (E["mc"] < 3e8)); k = k[np.lexsort((-E["sc"][k], E["i"][k]))]; s_ = np.c_[k, np.zeros(len(k)), np.full(len(k), 21), np.full(len(k), 20), np.full(len(k), 1 / 20)]
y0 = yr[np.maximum(E["i"][k], 0)] >= 2016; g0 = 1 / E["eo"][k] - 1; f_ = np.isfinite(g0) & y0; print("live form picks since 2016", int(y0.sum()), "bought at the open", int(f_.sum()), "open to close of the first day %+.2f%% (median %+.2f)" % (100 * g0[f_].mean(), 100 * np.median(g0[f_])), "half-spread + commission mean %.2f%%" % (100 * E["hc"][k][y0].mean()))
n_ = 0; keep = {}
def run(ord_, cost, ms, mb, late=False):
    """ms, mb: sale / buy cost beyond commission; None = the half-spread; late: buys wait for the close of the same day"""
    q = ord_[:, 0].astype(int); eo = np.full(len(q), np.nan) if late else E["eo"][q] * (1 + .001 * cost); hs = E["hc"][q] - .0005; hb = cost * (.0005 + (hs if mb is None else np.full(len(q), mb))); hx = cost * (.0005 + (hs if ms is None else np.minimum(hs, ms) if np.isscalar(ms) and ms > 0 else ms * hs * -1)); r, v, c, t = (np.zeros(T) for _ in range(4)); i = E["i"][q]
    La.acct(T, R.shape[1], pp(R, "f4"), len(q), pp(i, "i4"), pp(E["j"][q], "i4"), pp(eo, "f8"), pp(hb, "f8"), pp(hx, "f8"), pp(ord_[:, 2], "i4"), pp(ord_[:, 4], "f8"), pp(ord_[:, 1], "i4"), pp(ord_[:, 3], "i4"), pp(TB, "f8"), S0, *[x.ctypes.data_as(ctypes.c_void_p) for x in (r, v, c, t)]); return r, v, c, t
for bn, od in (("blend", a), ("live simple form", s_)):
    for cost in (1., 2.):
        b0 = None; CH = None
        for nm, kw, kind in (("as it runs", dict(ms=None, mb=None), "short"), ("TWM for the short", dict(ms=None, mb=None), 2), ("sale in the closing auction, 0.06% slip", dict(ms=.0006, mb=None), "short"), ("same, half the half-spread lost", dict(ms=-.5, mb=None), "short"), ("same, quarter lost", dict(ms=-.25, mb=None), "short"), ("auction sale + TWM", dict(ms=.0006, mb=None), 2), ("quarter lost + TWM", dict(ms=-.25, mb=None), 2), ("buy at the first close too, 0.06%", dict(ms=.0006, mb=.0006, late=True), "short"), ("buy at the first close, half-spread both", dict(ms=None, mb=None, late=True), "short")):
            r, v, c, t = run(od, cost, **kw); h, x, C = us2.hedge(r, v, kind=kind, cost=cost, like=CH); CH = CH or C; b0 = h if b0 is None else b0; show(f"{bn} {cost:.0f}x {nm} [cost {100 * c[m].sum() * 252 / m.sum():.1f}, plain {stats(r)['cagr']:.1f}%]", h); diff("v as it runs", h, b0); keep[f"{bn}|{nm}|{cost:.0f}"] = h; n_ += 1
np.savez(MY / "data/us3.npz", **keep)
with open(MY / "trials.csv", "a") as f_: f_.write(f"us3,{n_},\"Filing Drift: auction sales, later buys, TWM\"\n")
# the auction on the very days the picks are sold (tickers of 2024-26)
y = pd.read_parquet(MY / "data/auc.parquet"); y = y[(y.a.abs() <= 5) & (y.v15 * 0 == 0)]; tk = pd.read_csv(RS / "round19/us_factory/data/names.csv") if (RS / "round19/us_factory/data/names.csv").exists() else None; print("ticker table", None if tk is None else list(tk.columns)[:8], glob.glob(str(RS / "round19/us_factory/data/*nam*")) + glob.glob(str(RS / "round19/us_factory/data/*tick*")))
