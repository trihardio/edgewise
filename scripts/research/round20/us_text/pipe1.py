"""Private share or convertible sales (8-K 3.02 with 1.01): who falls afterwards. Splits by other items, reaction, price state, repeat; and against matched stocks (same day, volatility, size and half-year return group)."""
from k8ev import *
def cells(e, h=63):
    """mean forward return of all $300m+ stocks in the same (volatility fifth, size third, half-year return third) cell on the same day, both legs ending at the last print"""
    g = pd.read_parquet(W / "grid.parquet", columns=["t", "j", "mc", "sd", "m126"]); tt = np.sort(g.t.unique()); G_ = {t: q for t, q in g.groupby("t")}; out = np.full(len(e), np.nan)
    for t0, idx in e.groupby(np.searchsorted(tt, e.k.values, "left") - 1).groups.items():
        if t0 < 0: continue
        q = G_[tt[t0]].dropna(subset=["m126", "sd"]); a = [pd.qcut(q.sd, 5, labels=False, retbins=True), pd.qcut(q.mc, 3, labels=False, retbins=True), pd.qcut(q.m126, 3, labels=False, retbins=True)]; code = a[0][0] * 9 + a[1][0] * 3 + a[2][0]; J = q.j.values; L_ = LAST[J]
        z = e.loc[idx]; s1 = z.sd60 if "sd60" in z else z.sd; cc = [np.clip(np.searchsorted(b[1][1:-1], v), 0, len(b[1]) - 2) for b, v in zip(a, (s1.fillna(s1.median()), z.mc, z.m126.fillna(0)))]; cz = cc[0] * 9 + cc[1] * 3 + cc[2]
        for k in np.unique(z.ent.values):
            x = np.minimum(np.minimum(k + h, T), L_ + 1); r = np.expm1(np.array(CS[T if 0 else int(min(k + h, T))])[J] - np.array(CS[k + 1])[J]).clip(-1, 3); al = L_ > k; m = pd.Series(r[al]).groupby(code.values[al]).mean()
            w = np.flatnonzero(z.ent.values == k); out[idx.values[w]] = m.reindex(cz[w]).values - 0
    return out
if __name__ == "__main__":
    k = pd.read_parquet(W / "k8.parquet"); k["items"] = k["items"].fillna(""); I = k["items"]; am = k.am.fillna(False).astype(bool); m = I.str.contains("3.02", regex=False) & I.str.contains("1.01", regex=False) & ~am
    q = k[m].sort_values(["j", "k"]).drop_duplicates(["j", "k"]); q["since"] = q.groupby("j").k.diff().fillna(9999); q = q[q.since >= 21]; e = features(q[["j", "k", "items", "since"]], hs=(1, 5, 21, 42, 63, 126)); e = e[(e.p >= 3) & (e.mc >= 3e8) & ~(e.dv20 < 2e6)].reset_index(drop=True); FP = agecol(); FE = feemat(); e["age"] = e.k - FP[e.j]; e["fee"] = FE[e.k.values, e.j.values]
    e["r"] = np.nan; e["m63"] = cells(e); s63 = np.expm1(np.array([CS[min(a + 63, T), b] - CS[a + 1, b] for a, b in zip(e.ent, e.j)])).clip(-1, 3); e["a63"] = s63 - e.m63; e.to_parquet(W / "e_pipe.parquet")
    H = lambda *a: np.logical_and.reduce([e["items"].str.contains(x, regex=False).values for x in a])
    def ln(lab, z): print(f"{lab:20s} n {len(z):5d} fee {100 * z.fee.mean():3.0f}%", " ".join("%d: %.2f(%.1f)" % (H_, 100 * (u := tstat(z[f"x{H_}"], z.k))[0], u[1]) for H_ in (5, 21, 63, 126)), "v matched %.2f(%.1f)" % (100 * (u := tstat(z.a63, z.k))[0], u[1]), "|", " ".join("%.1f" % (100 * z.a63[z.y.between(a, b)].mean()) for a, b in ((2010, 2014), (2015, 2019), (2020, 2022), (2023, 2026))), flush=True)
    ln("all", e); ln("with 2.03 debt", e[H("2.03")]); ln("no 2.03", e[~H("2.03")]); ln("with 2.01 deal", e[H("2.01")]); ln("no 2.01 no 2.03", e[~H("2.01") & ~H("2.03")]); ln("with 8.01", e[H("8.01")]); ln("with 7.01", e[H("7.01")]); ln("with 5.02", e[H("5.02")]); ln("with 3.03", e[H("3.03")]); ln("first in a year", e[e.since > 252]); ln("again in a year", e[e.since <= 252])
    ln("ran up 20%+ in 21", e[e.m21 > .2]); ln("fell 10%+ in 21", e[e.m21 < -.1]); ln("low vol half", e[e.sd60 < e.sd60.median()]); ln("high vol half", e[e.sd60 >= e.sd60.median()]); ln("cap 300m-1bn", e[e.mc < 1e9]); ln("cap 1bn+", e[e.mc >= 1e9]); ln("cap 3bn+", e[e.mc >= 3e9]); ln("day0 up", e[e.day0 > .02]); ln("day0 down", e[e.day0 < -.02])
