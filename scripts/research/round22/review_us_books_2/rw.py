"""Claim 4, blind: Report Week on my scores, S&P short of the invested share."""
from rd1 import *
R_ = panel(); hold = (1, 3, 5, 10, 21); lateok = mn < 1050
def week(mode, cost=1.):
    e = eve & np.isfinite(p15) & np.isfinite(po) & (mode != "open") & (lateok if mode == "read" else True); q = np.where(e, eo * p15 / po * (1 + cost * 2 * hs), eo * (1 + .001 * cost)); M, V, tr = [], [], None      # an evening purchase pays two more half-spreads
    for a_ in "gzs":
        for lo in (5e8, 2e9):
            for c in (.90, .95, .98):
                k = np.flatnonzero(base & (S[a_] > c) & (mc >= lo)); k = k[np.lexsort((-S[a_][k], f0[k]))]
                for H in hold:
                    for n in (10, 20):
                        r, v, ti, tx = sim(R_, f0[k], j[k], q[k], (hs[k] + .0005) * cost, H, n); w = np.r_[0, v[:-1]]; M.append(r - w * (spy - TB) - abs(np.diff(np.r_[0, v])) * .0002); V.append(v)
                        if (a_, lo, c, H, n) == ("z", 5e8, .95, 5, 20): tr = (k[ti], tx, M[-1])
    return np.array(M), np.array(V), tr
for nm, mode, cost in (("claimed", "lab", 1.), ("late reports wait", "read", 1.), ("opening only", "open", 1.), ("late wait, 2x costs", "read", 2.)):
    M, V, tr = week(mode, cost); o = chain20(M); show("Report Week " + nm, o); show("   mean of all", M.mean(0)); show("   simple", tr[2]); m = yr[f0[tr[0]]] >= 2016; x = tr[1][m]; print("     trades", len(x), "days", len(np.unique(f0[tr[0]][m])), "win", (x > 0).mean().round(2), "mean", (100 * x.mean()).round(2))
    if mode == "read" and cost == 1: rd = np.load(H_ / "data/rd1.npz")["late_reports_wait_for_the_opening"]; m = yr >= 2016; print("corr with Report Day", np.corrcoef(o[m], rd[m])[0, 1].round(2)); lab = pd.read_csv(LAB / "returns_report_week_hedged.csv"); lr = pd.Series(lab.iloc[:, 1].values, pd.to_datetime(lab.iloc[:, 0])).reindex(pd.to_datetime(days)).fillna(0).values; show("lab file", lr); print("corr with the lab", np.corrcoef(o[m], lr[m])[0, 1].round(2)); pd.DataFrame(dict(date=days[m], ret=o[m])).to_csv(H_ / "returns_report_week_rebuilt.csv", index=False)
