"""The lab's own scores on every $500m+ report (table openings, not only names with minute bars), with the 17:30 repair: Report Day and Report Week in my books."""
from base import *
n = 160810; at = np.load(RV / "attack.npz"); L = {k[2:]: at[k][:n] for k in at.files if k.startswith("L_")}; ds = np.load(LAB / "data/dayscore.npz")["s"][:n]; z0 = np.load(LAB / "data/dayblend.npy")[:n]; G = at["G"][:n]; R = panel(); DV = np.load(UF / "DV.npy", mmap_mode="r"); P = np.load(UF / "P.npy", mmap_mode="r")
i = np.minimum(L["a"].astype(int) + 1, T - 1); j = L["j"].astype(int); eo = 1 / np.maximum(L["g0"], 1e-9); ag = age(j, i); hs = L["hs"].astype("f8"); real = np.isfinite(P[i, j]) & ~((DV[i, j] == 0) & (SRC[j] == 1)); base = L["opn"] & real & np.isfinite(eo) & (eo > .5) & (eo < 2) & (hs < .005) & (L["mc"] >= 5e8) & (L["px"] >= 2) & (ag < 3) & (yr[i] >= 2014)
e = pd.read_parquet(LAB / "data/rd_eve.parquet").drop_duplicates("a").set_index("a").reindex(np.arange(n)); b15, mn, op, last = (e[k].values.astype("f8") for k in ("b15", "mn", "op", "last")); assert np.nanmax(np.abs(e.i.values - i)[np.isfinite(e.i.values)]) == 0; S = dict(z=np.nan_to_num(z0, nan=.5), g=np.nan_to_num(G, nan=.5), s=np.nan_to_num(ds, nan=.5)); m = yr >= 2016
def chain20(M, top=20):
    o = TB.copy()
    for Y in range(2016, 2027): w = (yr >= 2014) & (yr < Y); C = np.argsort([-sh((x - TB)[w]) for x in M])[:top]; o[yr == Y] = M[C][:, yr == Y].mean(0)
    return o
def day(sc, cut, up, k_, late, cost=1.):
    ev = np.isfinite(b15) & np.isfinite(op) & np.isfinite(last) & (~late | (mn < 1050)) if late is not None else np.zeros(n, bool); gx = np.where(ev, op / np.where(ev, b15, 1) / eo, 1 / eo); x = np.clip(gx - 1, -.6, .6) - cost * (np.where(ev, 4, 2) * hs + np.where(ev, .001, .002)); u_ = np.ones(n, bool) if up is None else ~ev | (b15 / last - 1 > up); o = np.flatnonzero(base & (S[sc] > cut) & u_); o = o[np.lexsort((-S[sc][o], np.where(ev[o], mn[o], 9e9), i[o]))]; I = i[o]; o = o[np.arange(len(o)) - np.searchsorted(I, I) < k_]; return TB + np.bincount(i[o], x[o] / k_, T)
def week(late, cost=1.):
    ev = np.isfinite(b15) & np.isfinite(op) & (~late | (mn < 1050)); q = np.where(ev, eo * b15 / op * (1 + 2 * hs * cost), eo * (1 + .001 * cost)); M = []
    for sc in "gzs":
        for lo in (5e8, 2e9):
            for c in (.9, .95, .98):
                k = np.flatnonzero(base & (S[sc] > c) & (L["mc"] >= lo)); k = k[np.lexsort((-S[sc][k], i[k]))]
                for H in (1, 3, 5, 10, 21):
                    for p in (10, 20): r, v, *_ = sim(R, i[k], j[k], q[k], (hs[k] + .0005) * cost, H, p); w = np.r_[0, v[:-1]]; M.append(r - w * (spy - TB) - abs(np.diff(np.r_[0, v])) * .0002)
    return chain20(np.array(M))
VR = [(a_, c, w, k) for a_ in "zgs" for c in (.90, .95, .98) for w in (None, 0., .02) for k in (5, 10, 20)]; F, Tr = np.array(False), np.array(True)
x_ = chain20(np.array([day(a_, c, w, k, Tr) for a_, c, w, k in VR])); pd.DataFrame(dict(date=days[m], ret=x_[m])).to_csv(H_ / "returns_report_day_all_names_corrected.csv", index=False); f_ = lambda x: [round(100 * (x[m] > 0)[np.abs(x[m] - TB[m]) > 1e-9].mean())]; print("all names: green share of trading days", f_(x_), "trading days", (np.abs(x_[m] - TB[m]) > 1e-9).sum(), "worst day", (100 * x_[m].min()).round(1), "corr with fresh Filing Drift hedged", np.corrcoef(x_[m], np.load(H_ / "data/fd1.npz")["l_hL"][m])[0, 1].round(2))
print("reports", base.sum(), "z over .95 from 2016", (base & (S["z"] > .95) & (yr[i] >= 2016)).sum())
for nm, late, cost in (("Report Day, all names, as claimed", F, 1.), ("Report Day, all names, late reports wait", Tr, 1.), ("  2x costs", Tr, 2.), ("Report Day, opening auction only", None, 1.)): show(nm, chain20(np.array([day(a_, c, w, k, late, cost) for a_, c, w, k in VR])))
show("Report Week as claimed", week(F)); r = week(Tr); show("Report Week, late reports wait", r); show("  2x costs", week(Tr, 2.)); pd.DataFrame(dict(date=days[m], ret=r[m])).to_csv(H_ / "returns_report_week_corrected.csv", index=False)
lab = pd.read_csv(LAB / "returns_report_week_hedged.csv"); lr = pd.Series(lab.iloc[:, 1].values, pd.to_datetime(lab.iloc[:, 0])).reindex(pd.to_datetime(days)).fillna(0).values; print("corr with the lab's file", np.corrcoef(r[m], lr[m])[0, 1].round(3)); d = pd.read_csv(H_ / "returns_report_day_minute_names_corrected.csv").ret.values; print("corr with Report Day repaired", np.corrcoef(r[m], d)[0, 1].round(2))
