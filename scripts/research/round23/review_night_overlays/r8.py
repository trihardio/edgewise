"""Step 7: versions chosen on the table's costs as the lab does; day half inside; dead companies at their true share; files."""
import r4; from r4 import *
_, _, _, ct = load("given", "table"); s = slice(A16, ZZ); case("choice on table costs", ("steady", "aggressive", "moonshot"), ch=ct)
g = {}
for n, c, day in (("careful choice", ch, 0), ("table choice", ct, 0), ("careful choice, day half in", ch, 1), ("table choice, day half in", ct, 1)):
    r0 = account(t, d, sc, c, dk, en, dy * day, S=0.)[0]; r, ov, I = account(t, d, sc, c, dk, en, dy * day); r2, ov2, _ = account(t, d, sc, c, dk2, en2, dy2 * day, cost=2.); print(n, "without", st(r0[s]), "with", st(r[s]), "2x with", st(r2[s]), "overlay", st(ov[s]), "2x", st(ov2[s]), "|", yrs(r[s]), "| overlay March 2020 %.1f" % (100 * (np.prod(1 + ov[(DT > "2020-02-19") & (DT <= "2020-03-18")]) - 1))); g[n] = (r, ov)
# dead companies seen by the repair are about half of all dead releases: draw as many again from the dead events of the same year, at the cost of random live ones' slots
rng = np.random.default_rng(5); out = []
for j in range(6):
    dead = np.flatnonzero((t.kind == "sec").to_numpy() & (t.y < 2024).to_numpy()); tt = pd.concat([t, t.iloc[dead].assign(j=lambda x: x.j + 100000)], ignore_index=True); live = (t.kind == "real").to_numpy() & (t.y < 2024).to_numpy(); s3 = np.r_[sc, sc[dead]]; k = np.flatnonzero(live); drop = rng.choice(k, min(len(dead), len(k) // 5), False); s3[drop] = np.nan; o = np.argsort(tt.k.to_numpy(), kind="stable"); tt = tt.iloc[o].reset_index(drop=True); s3 = s3[o]; out.append(st(account(tt, arr(tt), s3, ch, dk, en, dy * 0)[1][s])[0])
print("overlay with dead doubled and as many live ones (at most a fifth) removed, 6 draws:", [float(x) for x in out])
wr = lambda f, x: pd.DataFrame(dict(date=DT[s].date, ret=np.round(x[s], 8))).to_csv(ME / f, index=False)
wr("returns_us_account_with_overlooked_rebuilt.csv", g["careful choice"][0]); wr("returns_overlooked_third_rebuilt.csv", g["careful choice"][1]); wr("returns_us_account_with_overlooked_and_day_half_rebuilt.csv", g["careful choice, day half in"][0])
x = g["careful choice"][1][s]; f = lambda F: round(100 * float((pd.Series(x, DT[s]).add(1).resample(F).prod().sub(1) > 0).mean())); print("overlay since 2022 a year", round(252e2 * g["careful choice"][1][yr >= 2022].mean(), 2), "without 2024", round(252e2 * x[yr[s] != 2024].mean(), 2), "2025-26", round(252e2 * x[yr[s] >= 2025].mean(), 2))
