"""The tables of f2 for the liquid part only (Nasdaq-100 members; Nasdaq names of $10bn+), and where the report session's move is made: night or day."""
from lab import *
F = pd.read_parquet(D / "feat2.parquet"); F = F[(F.mc >= 2e9) & (F.dv.fillna(2e7) >= 1e7) & (F.p >= 3) & F.prt & (F.y >= 2010)].reset_index(drop=True); t, q = F.rd.values, F.q.values; Q = mon[t] // 3
OC_ = np.array(oc()); day = OC_[t, q]; ngt = F.x0.values - day
print("report session, hedged bps: night / day / total (t)")
for lab, u in (("members", F.mem.values), ("nas 2bn+", F.nas.values), ("nyse", ~F.nas.values), ("top 30 by value", F.groupby("rd").mc.transform("size").values * 0 + F.mc.values >= 1.5e11)):
    for a, b in ((2011, 2015), (2016, 2020), (2021, 2023), (2024, 2026)):
        m = u & F.y.between(a, b).values; o = [tstat(np.clip(x[m], -.3, .3), t[m]) for x in (ngt, day, F.x0.values)]; print(f"{lab:16s} {a}-{b} n {m.sum():5d}", " ".join("%+.0f(%.1f)" % (1e4 * v[0], v[1]) for v in o), "| amc", "%+.0f(%.1f)" % (1e4 * (v := tstat(np.clip(F.x0.values[m & (F.when == "A").values], -.3, .3), t[m & (F.when == "A").values]))[0], v[1]))
for y in ("x0", "n5", "n21", "n63"):
    z_ = np.load(D / f"f2_{y}.npz"); S, nm, Y = z_["S"], z_["nm"], z_["Y"]; ok = np.isfinite(Y); assert len(Y) == len(F); o = []
    for i, c in enumerate(nm):
        r = S[:, i]; s = np.where(r > .75, 1., np.where(r <= .25, -1., np.nan)); a = {"f": str(c)}
        for lab, u in (("mem", F.mem.values), ("n10", F.nas.values & (F.mc.values >= 1e10)), ("nx", F.nas.values & ~F.mem.values), ("ny10", ~F.nas.values & (F.mc.values >= 1e10)), ("mem_e", F.mem.values & (F.y.values < 2019)), ("mem_l", F.mem.values & (F.y.values >= 2019))):
            m = u & np.isfinite(s) & ok; b = Y[u & ok].mean() if (u & ok).any() else 0; mu, tt, n, _ = tstat(s[m] * (Y[m] - b), t[m] if y == "x0" else Q[m]); a[lab] = 200 * mu; a["t_" + lab] = tt
        o.append(a)
    o = pd.DataFrame(o); o["k"] = o.t_mem.abs(); o = o.sort_values("k", ascending=False).drop(columns="k"); o.to_csv(D / f"f3_{y}.csv", index=False); print(y); print(o.head(10).round(1).to_string(index=False))
