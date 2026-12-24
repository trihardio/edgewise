"""One fact at a time, no look-ahead: a fact is ranked against the events of the previous four quarters; top fifth minus bottom fifth of what followed.
f2.py <y> [min mc, $bn] : y = x0 (report session, bought at the close before), n5 n21 n63 (from the open of rd+1 on, hedged)"""
from lab import *
y = sys.argv[1]; F = pd.read_parquet(D / "feat2.parquet"); lo = float(sys.argv[2]) if len(sys.argv) > 2 else 2
F = F[(F.mc >= lo * 1e9) & (F.dv.fillna(2e7) >= 1e7) & (F.p >= 3) & F.prt & (F.y >= 2010)].reset_index(drop=True); t, q = F.rd.values, F.q.values
A, OC_, C, DV_, sd_ = abn(), oc(), cabn(), DV, np.load(D / "sd60.npy", mmap_mode="r"); t1 = np.minimum(t + 1, T - 1); A = np.array(A); OC_ = np.array(OC_)
F["z0"] = (F.x0 / F.sd.clip(.008)).clip(-8, 8); F["z0_gap"] = ((F.x0 - OC_[t, q]) / F.sd.clip(.008)).clip(-8, 8); F["z0_day"] = (OC_[t, q] / F.sd.clip(.008)).clip(-8, 8); F["dv0"] = np.log(np.array(DV_)[t, q] / F.dv).replace([np.inf, -np.inf], np.nan); F["z0_L"] = F.z0 + F[["L1", "L2", "L3"]].sum(axis=1); F["z01"] = np.minimum(F.z0, F.L1)
if y[0] == "n": h = int(y[1:]); C = np.array(C); ok = t + h < T; F["Y"] = np.where(ok, C[np.minimum(t + h, T - 1) + 1, q] - C[t1, q] - (A[t1, q] - np.where(np.isfinite(OC_[t1, q]), OC_[t1, q], A[t1, q])), np.nan)
else: F["Y"] = F[y]
sched = ((t - F.groupby("q").rd.shift(1).values) >= 45) & (F.late.abs().fillna(0) <= 10); F["Y"] = F.Y.clip(-.35, .35).where(sched | (y != "x0")); Q = mon[t] // 3; nm = [c for c in F.columns if c in "z0 z0_gap z0_day z0_L z01 dv0 L1 L2 L3 L4 Lm Lmean8 Labs8 same streak P1 m1 m3 m5 m10 m21 m63 m252 sinceL late gapq amc pz30 own_on_pz np30 pz5 pm21 pm5 own_pdays link pshare pgap21 sea10 sea40 crowd ind40 q5 q21 q63 qvol hi lsize ldv lsd beta dvr".split() or c.startswith("r_")]
if y == "x0": nm = [c for c in nm if not c.startswith("z0") and c not in ("dv0",)]
X = F[nm].values.astype("f4"); S = np.full(X.shape, np.nan, "f4")
for a in np.unique(Q)[3:]:
    ref = (Q < a) & (Q >= a - 4); m = np.flatnonzero(Q == a)
    for i in range(len(nm)):
        v = np.sort(X[ref, i][np.isfinite(X[ref, i])])
        if len(v) > 100: S[m, i] = np.where(np.isfinite(X[m, i]), (np.searchsorted(v, X[m, i], "left") + np.searchsorted(v, X[m, i], "right")) / 2 / len(v), np.nan)
np.savez(D / f"f2_{y}.npz", S=S, nm=nm, Y=F.Y.values, t=t, q=q); o = []; Y = F.Y.values; ok = np.isfinite(Y)
for i, c in enumerate(nm):
    r = S[:, i]; a = {"f": c}; s = np.where(r > .8, 1., np.where(r <= .2, -1., np.nan))
    for lab, u in (("nas", F.nas.values), ("nyse", ~F.nas.values), ("e", F.y.values < 2019), ("l", F.y.values >= 2019), ("l3", F.y.values >= 2023)):
        m = u & np.isfinite(s) & ok; base = Y[u & ok].mean(); mu, tt, n, _ = tstat(s[m] * (Y[m] - base), t[m] if y == "x0" else Q[m]); a[lab] = 200 * mu; a["t" + lab] = tt
    a["min"] = min(abs(a["tnas"]), abs(a["tnyse"])) if a["tnas"] * a["tnyse"] > 0 else 0; o.append(a)
o = pd.DataFrame(o).sort_values("min", ascending=False); o.to_csv(D / f"f2_{y}.csv", index=False); print(y, len(F), "scheduled", round(sched.mean(), 2), "base", round(100 * np.nanmean(Y), 3)); print(o.head(26).round(2).to_string(index=False))
