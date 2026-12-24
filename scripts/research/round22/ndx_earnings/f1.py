"""One fact at a time: top fifth minus bottom fifth (ranked inside the calendar quarter) of the hedged move over the report session"""
from lab import *
F = pd.read_parquet(D / "feat2.parquet"); y = sys.argv[1] if len(sys.argv) > 1 else "x0"; F = F[(F.mc >= 2e9) & (F.dv.fillna(2e7) >= 1e7) & (F.p >= 3) & F.prt & (F.y >= 2011)]; F["Y"] = F[y].clip(-.3, .3); F["qq"] = mon[F.rd] // 3
nm = [c for c in F.columns if c in "L1 L2 L3 L4 Lm Lmean8 Labs8 same streak P1 m1 m3 m5 m10 m21 m63 m252 sinceL late gapq amc pz30 own_on_pz np30 pz5 pm21 pm5 own_pdays link pshare pgap21 sea10 sea40 crowd ind40 q5 q21 q63 qvol hi lsize ldv lsd beta dvr".split() or c.startswith("r_")]; o = []
R_ = F.groupby("qq")[nm].rank(pct=True)
for c in nm:
    a = {"f": c}; r = R_[c]
    for lab, u in (("nas", F.nas), ("nyse", ~F.nas), ("e", F.y < 2019), ("l", F.y >= 2019)):
        s = np.where(r > .8, 1., np.where(r <= .2, -1., np.nan)); m = u.values & np.isfinite(s); x = s * (F.Y.values - F.Y.values[u.values & np.isfinite(r.values)].mean()); mu, t, n, _ = tstat(np.where(m, x, np.nan), F.rd.values); a[lab] = 200 * mu; a["t" + lab] = t
    a["min"] = min(abs(a["tnas"]), abs(a["tnyse"])) if a["tnas"] * a["tnyse"] > 0 else 0; o.append(a)
o = pd.DataFrame(o).sort_values("min", ascending=False); o.to_csv(D / f"f1_{y}.csv", index=False); print(len(F), len(nm)); print(o.head(28).round(2).to_string(index=False))
