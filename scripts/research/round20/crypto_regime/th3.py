"""Which coins to hold after a market-wide spike (either way): fifths of the universe by facts known at the event hour, 24 h and 72 h ahead, basket mean removed."""
from hr import *
M = market(); U = uni80(); o, c, qv, fu = (C.L(f, "r") for f in ("open", "close", "qv", "fund"))
z = (M.mk / M.mk.rolling(720, min_periods=400).std().shift(1)).to_numpy(); n = M.n.to_numpy(); out = []
for sg in (1, -1):
    last = -999
    for q in np.flatnonzero((sg * z >= 2.5) & (n >= 20)):
        if q - last < 24 or q + 74 > C.T or q < 24 * 60: continue
        last = q; I = np.flatnonzero(U[:, q // 24]); cl = np.array([c[i, q - 24 * 60:q + 1] for i in I]); p1 = np.array([o[i, q + 1] for i in I]); f24 = np.array([o[i, q + 25] for i in I]) / p1 - 1; f72 = np.array([o[i, q + 73] for i in I]) / p1 - 1
        r = cl[:, 1:] / cl[:, :-1] - 1; mk = M.mk.to_numpy()[q - 24 * 60 + 1:q + 1]; b = np.array([np.nansum(np.nan_to_num(x) * mk) for x in r]) / (mk ** 2).sum()
        F = dict(hour=r[:, -1], res=r[:, -1] - b * mk[-1], beta=b, d1=cl[:, -2] / cl[:, -26] - 1, d7=cl[:, -2] / cl[:, -170] - 1, d30=cl[:, -2] / cl[:, -722] - 1, hi60=cl[:, -2] / np.nanmax(cl, 1),
                 fund=np.array([np.nansum(fu[i, q - 71:q + 1]) for i in I]), vsp=np.array([qv[i, q] / np.nanmean(qv[i, q - 168:q]) for i in I]), size=np.array([np.nansum(qv[i, q - 168:q]) for i in I]), vol=np.nanstd(r, 1))
        for k, x in F.items():
            rk = pd.Series(x).rank(pct=True).to_numpy()
            for lo, hi, nm in ((0, .2, "Q1"), (.8, 1, "Q5")):
                s = (rk > lo) & (rk <= hi); out.append((sg, q, k, nm, np.nanmean(f24[s]) - np.nanmean(f24), np.nanmean(f72[s]) - np.nanmean(f72)))
E = pd.DataFrame(out, columns=["sg", "t", "fact", "leg", "x24", "x72"]); E["y"] = C.idx[E.t].year; E.to_parquet(D / "th3.parquet")
print(E[E.fact == "beta"].groupby("sg").t.nunique().to_dict())
P = E.pivot_table(index=["sg", "t", "y", "fact"], columns="leg", values=["x24", "x72"]); S = pd.DataFrame({h: P[h]["Q5"] - P[h]["Q1"] for h in ("x24", "x72")}).reset_index()
for h in ("x24", "x72"):
    g = S.groupby(["sg", "fact"])[h]; a = pd.DataFrame(dict(mean=g.mean() * 100, t=g.mean() / g.std() * g.size() ** .5)); Y = (S.pivot_table(index=["sg", "fact"], columns="y", values=h) * 100); print(h); print(a.join(Y).round(2).to_string())
