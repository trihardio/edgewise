"""Luck: the same companies on other days, other drug companies on the same morning, the failure wording on top, and the model fee against IBKR's real list of 23 December 2026."""
from t3_miss import *
d = pd.read_parquet(W / "e_gd.parquet"); d = d[(d.p >= 1) & (d.mc >= 2e7) & (d.mc < 2e9) & (d.gap > -3)].copy(); I = d["items"]; d["news"] = I.str.contains("8.01|7.01") & ~I.str.contains("2.02|3.02|1.01"); d["pa"] = d.p * np.exp(d.gap); a = d[d.news & (d.pa >= 1) & (d.gap < -.105) & (d.dv > 3e5)].copy(); a["q"] = a.m21; rng = np.random.default_rng(3); hs = (1, 5, 10, 21); line(a, "the events", hs)
# same company, other mornings with an ordinary news-only 8-K
o = d[d.news & d.j.isin(a.j) & (d.gap.abs() < .05)]; line(o, "same companies, quiet news mornings", hs)
s = pd.DataFrame([(j, k + rng.integers(30, 250) * rng.choice([-1, 1])) for j, k in zip(a.j, a.k) for _ in range(5)], columns=["j", "k"]); s["sess"] = -1; c = study(s, hs); c = c[(c.p >= 1) & (c.mc >= 2e7)]; line(c, "same companies, random days", hs)
c = d[~d.news & (d.gap < -.105) & (d.pa >= 1)]; line(c, "same fall, 8-K of another kind", hs)
f = pd.concat([hits(n)[["j", "k"]] for n in ("trialmiss", "fail1", "fail2", "futil", "stop1")]).drop_duplicates(); f["w"] = True; a = a.merge(f, on=["j", "k"], how="left"); a["w"] = a.w.fillna(False).astype(bool); line(a[a.w], "with failure words", hs); line(a[~a.w], "without", hs)
r2 = pd.concat([hits(n)[["j", "k"]] for n in ("crl2",)]).drop_duplicates(); r2["c"] = True; a = a.merge(r2, on=["j", "k"], how="left"); line(a[a.c.fillna(False).astype(bool)], "refusal", hs)
for u, v in ((0, 45), (45, 90), (90, 1e9)):
    pass
a["wd"] = pd.to_datetime(days[a.k]).dayofweek; line(a[a["m21"] > 0], "rose in the month before", hs); line(a[a.m126 < -.5], "down 40% in half a year before", hs); line(a[a.m126 > 0], "up in half a year before", hs)
b = pd.read_csv(UT / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [x.strip("#") for x in b.columns]; b = b[b.CUR == "USD"].drop_duplicates("SYM").set_index("SYM"); YS_ = np.load(F19 / "meta.npz")["YS"]
z = a[a.k >= T - 130].copy(); z["sym"] = YS_[z.j]; z["real"] = pd.to_numeric(z.sym.map(b.FEERATE), errors="coerce"); z["avail"] = z.sym.map(b.AVAILABLE); z["mod"] = [100 * np.nanmax([x, FEE[min(int(k) + 2, T - 1), int(j)]]) for x, k, j in zip(z.fee, z.k, z.j)]; z["now"] = 100 * FEE[T - 1, z.j.values]; z["d"] = days[z.k]
print(z[["sym", "d", "gap", "pa", "mod", "now", "real", "avail", "r21"]].round(2).to_string()); print("mean fee: model at event", z["mod"].mean().round(1), "model now", z.now.mean().round(1), "IBKR now", z.real.mean().round(1), "median", z["mod"].median().round(1), z.now.median().round(1), z.real.median())
