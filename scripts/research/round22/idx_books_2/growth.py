"""Falling profit as a reason not to hold: which form of the fact, and a yearly choice from earlier years only. growth.py"""
from veto import *
e = pd.read_parquet(RR / "round21/idx_reports/data/events.parquet"); pos = {n: j for j, n in enumerate(s.names)}; e = e[e.code.isin(pos) & e.time.notna()].sort_values("time"); t = s.days.searchsorted(pd.DatetimeIndex(e.time).normalize()); jj = e.code.map(pos).to_numpy()
def state(v, life=130, lo=0):
    m = np.full((T, N), np.nan, "float32")
    for a, j, x in zip(t, jj, v):
        if a < T: m[a:min(a + life, T), j] = np.nan; m[min(a + lo, T):min(a + life, T), j] = x
    return m
g = e.g_np.to_numpy("float64"); q0, q1 = e.q_np.to_numpy("float64"), e.q_np_ly.to_numpy("float64")
ST = {"g_np": state(g), "g_pbt": state(e.g_pbt.to_numpy("float64")), "g_sales": state(e.g_sales.to_numpy("float64")), "g_core": state(e.g_core.to_numpy("float64")), "g_ytd": state(e.g_ytd.to_numpy("float64")), "loss": state(np.where(np.isfinite(q0), (q0 < 0) * 1., np.nan)), "sue": state(e.sue_p.to_numpy("float64")), "two": state(np.where(np.isfinite(g) & np.isfinite(e.g_np1.to_numpy("float64")), np.maximum(g, e.g_np1.to_numpy("float64")), np.nan))}
def lt(k, x):
    with np.errstate(invalid="ignore"): return ST[k] < x
FL = {"profit lower than a year ago": lt("g_np", 0), "down by a third": lt("g_np", -.2), "down by half": lt("g_np", -1 / 3), "down by three quarters": lt("g_np", -.6), "turned to a loss": lt("g_np", -.999), "loss": ST["loss"] == 1, "before tax, down by half": lt("g_pbt", -1 / 3), "core profit down by half": lt("g_core", -1 / 3), "year to date down by half": lt("g_ytd", -1 / 3), "sales lower": lt("g_sales", 0), "sales down by a fifth": lt("g_sales", -.111), "both profit and sales lower": lt("g_np", 0) & lt("g_sales", 0), "down by half, two quarters": lt("two", -1 / 3), "drop over 1% of value": lt("sue", -.01)}
FL |= {f"growth rank lowest {q:.0%}": np.nan_to_num(G["growth"], nan=1) < q for q in (.1, .2, .3, .4)}
if __name__ == "__main__":
    y0 = "2020-07-01"; B = {c: suite(None, y0, False, c) for c in (1., 2.)}; res = {}; print("base: " + " | ".join(f"{k} {np.mean([st(x, None, '2000')['cagr'] for x in v]):.1f}% {np.mean([sh(x) for x in v]):.2f}" for k, v in B[1.].items()))
    for nm, M in FL.items():
        h = held_test(M, y0); print(f"{nm:28s} {h}", flush=True)
        for ex in (False, True): A = suite(M, y0, ex); res[nm, ex] = A; show("  no buy" if not ex else "  no buy + sell", diff(A, B[1.]))
        show("  no buy + sell, 2x costs", diff(suite(M, y0, True, 2.), B[2.]))
    top = {"growth rank top 20%": np.nan_to_num(G["growth"], nan=0) > .8, "has no report": ~np.isfinite(G["growth"])}
    for nm, M in top.items(): print(f"{nm:28s} {held_test(M, y0)}")
    for lo, hi in ((0, 20), (20, 60), (60, 130)): m = np.nan_to_num(state(g, hi, lo), nan=9) < -1 / 3; print(f"down by half, sessions {lo}-{hi} after the report: {held_test(m, y0)}")
    # each January the form with the best mean gain in Sharpe over the four families so far, or none
    fam = list(B[1.]); ch = {f: [[] for _ in B[1.][f]] for f in fam}; p = []
    for Y in range(2022, 2027):
        sc_ = {k: np.mean([np.mean([sh(x[:str(Y - 1)]) - sh(y[:str(Y - 1)]) for x, y in zip(A[f], B[1.][f])]) for f in fam]) for k, A in res.items()}; k = max(sc_, key=sc_.get); k = k if sc_[k] > 0 else None; p.append(k)
        for f in fam:
            for i, y in enumerate(B[1.][f]): ch[f][i].append((res[k][f][i] if k else y)[str(Y)])
    C1 = {f: [pd.concat(x) for x in ch[f]] for f in fam}; B1 = {f: [y["2022":] for y in B[1.][f]] for f in fam}; print("chosen", p); show("CHOSEN each January, 2022-26", diff(C1, B1))
    for Y in range(2022, 2027): show(f"   {Y}", diff({f: [x[str(Y)] for x in C1[f]] for f in fam}, {f: [x[str(Y)] for x in B1[f]] for f in fam}))
    al = {f: [sum(res[k][f][i] for k in res if k[1]) / sum(k[1] for k in res) for i in range(len(B[1.][f]))] for f in fam}; show("mean of all forms (sub-accounts)", diff(al, B[1.])); trials("growth", len(res) + 2, "forms of falling profit as veto and sale in four book families")
