"""Gap Drift with the real earnings calendar (8-K item 2.02 acceptance times): hedged return after the first full session that traded the report, by size of the reaction. Members of their day, 2008-26."""
from us_feat import *
Z = setup(); F = feats(Z); sy = list(Z["sym"]); C = pd.DataFrame(Z["C"]).ffill(limit=250).to_numpy("float32"); O = np.where(np.isfinite(Z["O"]), Z["O"], C); n = len(C); s = sy.index("SPY"); y = Z["dt"].year.to_numpy()
er = pd.read_parquet(D / "er.parquet"); a = pd.to_datetime(er.acc, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); t = np.where(a.dt.hour >= 16, Z["dt"].searchsorted(a.dt.normalize(), side="right"), Z["dt"].searchsorted(a.dt.normalize(), side="left")); j = np.array([sy.index(x) for x in er.sym])
k = (t < n - 2) & (t > 260); t, j = t[k], j[k]; d = pd.DataFrame({"t": t, "j": j}).drop_duplicates(); t, j = d.t.to_numpy(), d.j.to_numpy(); k = Z["U"][t, j]; t, j = t[k], j[k]; b = np.clip(F["beta"][t, j], .3, 2.5)
r = C[t, j] / C[t - 1, j] - 1 - b * (C[t, s] / C[t - 1, s] - 1); z = r / F["evol"][t, j]; big = Z["big"][t, j]; eras = [(2008, 2012), (2013, 2017), (2018, 2021), (2022, 2024), (2025, 2026)]
print("reports", len(t), "abs reaction", round(float(np.nanmean(np.abs(r))) * 100, 2), "%")
def hed(h, a0=1): e = np.minimum(t + h, n - 1); x = C[e, j] / O[t + a0, j] - 1 - b * (C[e, s] / O[t + a0, s] - 1); return np.where(t + h < n, np.clip(x, -.9, 2), np.nan)
H = {h: hed(h) for h in (5, 20, 60)}
for nm, u in (("big", big), ("mid/small", ~big)):
    for q, m in (("z>4", z > 4), ("z 2..4", (z > 2) & (z <= 4)), ("z 1..2", (z > 1) & (z <= 2)), ("z -2..-1", (z < -1) & (z >= -2)), ("z -4..-2", (z < -2) & (z >= -4)), ("z<-4", z < -4)):
        m = m & u; print(f"{nm:9s} {q:9s} n{int(m.sum()):5d}", " | ".join(f"{h}d " + " ".join(f"{100 * np.nanmean(v[m & (y[t] >= p) & (y[t] <= w)]):5.2f}" for p, w in eras) for h, v in H.items()))
# the days before a report: expected date = last year's report + 364 days, known a year ahead
S = set(zip(t, j)); dd = Z["dt"]; e = dd.searchsorted(dd[t] + pd.Timedelta(days=364)); k = e < n - 6; e, je = e[k], j[k]; k = Z["U"][e - 5, je]; e, je = e[k], je[k]; be = np.clip(F["beta"][e - 5, je], .3, 2.5)
for p, q in ((-4, 0), (-4, 3), (-2, 1)):
    x = C[e + q, je] / O[e + p, je] - 1 - be * (C[e + q, s] / O[e + p, s] - 1); print("expected report, open", p, "to close", q, " ".join(f"{100 * np.nanmean(x[(y[e] >= a0) & (y[e] <= w)]):5.2f}" for a0, w in eras), "n", len(x))
