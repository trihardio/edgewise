from cef import *
def chain(A, y0=2006):
    out = []; pk = {}
    for y in range(y0, 2028):
        a = A[A.index.year < y]["2003":]; b = (a.mean() / a.std()).idxmax(); pk[y] = b; out.append(A[b][A.index.year == y])
    return pd.concat(out), pk
if __name__ == "__main__":
    A = pd.read_pickle(D / "fam_c1_d1.pkl"); A.columns = A.columns.set_names(["f", "K", "kap", "g", "h", "t"]); L = A.loc[:, (A.columns.get_level_values("h") == "0") & (A.columns.get_level_values("t") > 0)]
    for f in ("ens", "mix", "frm"): s, pk = chain(L.xs(f, axis=1, level="f")); show(f"chain, {f} only", s); show(f"  averaged", L.xs(f, axis=1, level="f").mean(axis=1)); print("   picks", pk[2027])
    for k in (10, 20): show(f"averaged K{k}", L.xs(k, axis=1, level="K").mean(axis=1))
    for k in (0, .005, .01, .02): show(f"averaged tilt {k}", L.xs(k, axis=1, level="kap").mean(axis=1))
    for g in ("mean", "cr50"): show(f"averaged gate {g}, tilt>0", L.loc[:, L.columns.get_level_values("kap") > 0].xs(g, axis=1, level="g").mean(axis=1))
    for t in (.1, .15, .2): show(f"averaged cap {t}", L.xs(t, axis=1, level="t").mean(axis=1))
    S = L["2006":]; q = pd.DataFrame({c: st(S[c]) for c in S}).T; print("cells: cagr %.1f to %.1f, Sharpe %.2f to %.2f, dd %.0f to %.0f" % (q.cagr.min(), q.cagr.max(), q.sr.min(), q.sr.max(), q.dd.min(), q.dd.max()), len(q))
    m = S.mean(axis=1); e = (1 + m).cumprod(); dd = e / e.cummax() - 1; print("worst falls of the average:", {str(k.date()): round(100 * v, 1) for k, v in dd.groupby(dd.index.year).min().nsmallest(6).items() for k in [dd[dd.index.year == k].idxmin()]})
