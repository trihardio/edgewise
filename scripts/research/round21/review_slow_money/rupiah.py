"""Rupiah account rebuilt: own dividend baskets from the exchange/Yahoo panel, own account."""
import sys, pickle; from lib import *
def ser(p, c=None):
    x = pd.read_parquet(p, columns=[c]) if c else pd.read_parquet(p); return x.iloc[:, 0].dropna()
def baskets(haircut=0.):
    m = pd.read_pickle(RS / "round19/idx52w/data/panel.pkl"); C, R, Vo, Dv = m["C"], m["R"], m["V"], m["D"]; idx = C.index; print("panel", C.shape, idx[0].date(), idx[-1].date(), list(m), flush=True)
    tr = (R > 0) & (Vo > 0); Rf = R.ffill(limit=250); val = (R * Vo).where(tr, 0).rolling(60).mean(); act = tr.astype("float32").rolling(120).mean()
    yl = Dv.fillna(0) / Rf.shift(1); print("div yield per event: names with an event by year", (Dv > 0).any().sum(), ((Dv > 0).groupby(idx.year).any().sum(axis=1)).to_dict()); print("events over 15% yield", int((yl > .15).sum().sum()), "of", int((Dv > 0).sum().sum()))
    d12 = Dv.fillna(0).rolling(250, min_periods=1).sum(); y1 = d12 / Rf; y3 = pd.concat([y1, d12.shift(250) / Rf.shift(250), d12.shift(500) / Rf.shift(500)]).groupby(level=0).min()
    ret = C.ffill().pct_change(fill_method=None).fillna(0).clip(-.6, 1.5).to_numpy("float64"); dead = (~tr.iloc[::-1].cummax().iloc[::-1]).to_numpy() & (np.arange(len(idx))[:, None] < len(idx) - 60)
    if haircut: # a name that never trades again loses this share on its first dead day
        first = dead & ~np.vstack([np.zeros((1, dead.shape[1]), bool), dead[:-1]]); ret = np.where(first, (1 + ret) * (1 - haircut) - 1, ret)
    px = Rf.to_numpy("float64"); tick = np.select([px < 200, px < 500, px < 2000, px < 5000], [1, 2, 5, 10], 25) / px; tick = np.nan_to_num(tick, nan=.05)
    mm = idx.to_period("M"); last = np.flatnonzero(np.r_[mm[1:] != mm[:-1], False]); Q = [p for p in last if idx[p].month % 3 == 0 and p > 260]
    out = {}; elig0 = ((Rf >= 60) & (act >= .9) & tr)
    pick = {}
    for N, M in ((20, 100), (15, 60), (30, 150)):
        for nm, Y in (("y1", y1), ("y3", y3)):
            W = {}
            for p in Q:
                e = elig0.iloc[p]; v = val.iloc[p].where(e).nlargest(M).index; s = Y.iloc[p][v].dropna(); s = s[s > 0].nlargest(N); W[p + 1] = [C.columns.get_loc(c) for c in s.index]
            h = np.zeros(C.shape[1]); o = np.zeros(len(idx)); cb = 1.
            for t in range(len(idx)):
                g = h * (1 + ret[t]); v = g.sum() + cb; r = v - 1; h = g / v; cb = cb / v
                if t in W and W[t]:
                    new = np.zeros_like(h); new[W[t]] = 1 / len(W[t]); d = new - h; k = (np.clip(d, 0, None) * (.0015 + tick[t]) + np.clip(-d, 0, None) * (.0025 + tick[t])).sum(); h, cb = new, 0.; r = (1 + r) * (1 - k) - 1
                o[t] = r
            out[f"{nm}_{N}of{M}"] = o; pick[f"{nm}_{N}of{M}"] = {str(idx[k])[:10]: [C.columns[j] for j in w] for k, w in W.items()}
    B = pd.DataFrame(out, idx); return B, pick
def account(B, off=0., cashmode="bi", usdiv=0.):
    U = usd(); fx = ser(RS / "round20/macro_new/data/bis_xru.parquet", "ID"); fx.index = pd.to_datetime(fx.index); fx = fx.reindex(U.index, method="ffill").where(U.index >= fx.index[0]); f = fx.pct_change(fill_method=None).fillna(0)
    print("fx jumps >6%", f[abs(f) > .06].round(3).to_dict()) if off == 0 and cashmode == "bi" and not usdiv else None
    bi = ser(RS / "round20/macro_new/data/bis_pol.parquet", "ID"); bi.index = pd.to_datetime(bi.index); on = pd.read_csv(RS / "round19/idx52w/data/IRSTCI01IDM156N.csv", index_col=0, parse_dates=True).iloc[:, 0]; on = pd.to_numeric(on, errors="coerce").dropna(); on.index = on.index + pd.offsets.MonthEnd(1)
    rate = pd.concat([on[on.index < bi.index[0]], bi]).reindex(U.index, method="ffill").shift(1); X = pd.DataFrame(index=U.index)
    lv = (1 + B.mean(axis=1)).cumprod(); X["DIV"] = lv.reindex(U.index, method="ffill").pct_change(fill_method=None)
    for a, tax in (("SPX", .019), ("NDX", .007), ("GLD", 0)): X[a] = (1 + U[a] - tax * usdiv / 252) * (1 + f) - 1
    X["cash"] = (rate * .8 if cashmode == "tax20" else rate - .75) / 100 / 252
    X = X["2000-01-01":].copy(); X.loc[X.index < "2020-01-01", "DIV"] -= off / 252; V, _ = value(U.index); V["DIV"] = 0.; return X.fillna(0), V.loc[X.index]
SETS = [("DIV", "GLD"), ("DIV", "SPX", "GLD"), ("DIV", "SPX", "NDX", "GLD"), ("SPX", "NDX", "GLD")]; COST = [.005, .0025, .0025, .0025]
def go(X, V, name, mult=1., show=False, slices=SLICES):
    A = ["DIV", "SPX", "NDX", "GLD"]; D = dial_all(X, A); T, A, mixes = weights(X, V, SETS, D, start=253); ch = {}; bench = X.SPX.to_numpy(); aw = 0
    for k in slices:
        rows, W, q, qm = T[k]; r, tu = simulate(X, A, rows, W, q, qm, np.array(COST) * mult); r = r.mean(2); s, p = january(r, X.index, bench, 2006, max(X.index[int(rows[0]) + 1], pd.Timestamp("2001-01-01"))); ch[k] = s
        aw = aw + W[-1][p[2026]].mean(0) / len(slices)
        if show: print(k, stats(s, X.cash), "picks", {str(COMBOS[j]): sum(v == j for v in p.values()) for j in set(p.values())}, flush=True)
    c = pd.DataFrame(ch).mean(axis=1); print(name, stats(c, X.cash), flush=True); return c, dict(zip(A, aw.round(3))), T
if __name__ == "__main__":
    B, pick = baskets(); B.astype("float64").to_parquet(ME / "data/baskets.parquet"); pickle.dump(pick, open(ME / "data/picks.pkl", "wb"))
    L = pd.read_parquet(LAB / "data/idx_books.parquet"); print("lab book cols", list(L.columns)[:40]); 
    for c in B: s = B[c]; print(c, "2001-05", round(((1 + s["2001":"2005"]).prod() ** (1 / 5) - 1) * 100, 1), "06-19", round(((1 + s["2006":"2019"]).prod() ** (1 / 14) - 1) * 100, 1), "20-26", round(((1 + s["2020":]).prod() ** (1 / 6.97) - 1) * 100, 1))
    X, V = account(B); print("inputs CAGR from 2006", {a: stats(X[a]["2006":], X.cash) for a in X})
    c, w, T = go(X, V, "base", show=True); print("weights now", w); print(years(c)); c.rename("ret").rename_axis("date").to_csv(ME / "data/rupiah.csv")
    lab = pd.read_csv(LAB / "returns_slow_rupiah.csv", index_col=0, parse_dates=True).ret; d = pd.concat([c, lab], axis=1).dropna(); print("corr", round(d.corr().iloc[0, 1], 4), "lab", stats(lab, X.cash)); print("lab years", years(lab))
    pickle.dump((X, V), open(ME / "data/rupiah.pkl", "wb"))
    go(X, V, "2x cost", 2.)
    X2, V2 = account(B, 3.); go(X2, V2, "3 points off until 2019"); X3, V3 = account(B, 0, "tax20", .15); c3, _, _ = go(X3, V3, "deposit tax 20%, US dividend tax 15%"); print(years(c3)); X4, V4 = account(B, 3., "tax20", .15); c4, _, _ = go(X4, V4, "all three"); c4.rename("ret").rename_axis("date").to_csv(ME / "data/rupiah_strict.csv")
