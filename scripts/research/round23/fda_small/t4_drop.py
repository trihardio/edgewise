"""Is it the failed trial or just a big fall? All drug companies with a one-day fall over 20/30/50% (entry next open), with and without a failure wording within 5 sessions; also earlier reaction of the wording events."""
from t3_miss import *
j_ = np.flatnonzero(DRUG); out = []
for j in j_:
    r = np.nan_to_num(col("R", j)); p = col("P", j); u = np.flatnonzero((r < -.2) & np.isfinite(p)); u = u[(u > 130) & (u + 1 < T) & (u < LS[j])]
    for t in u: out.append((j, t + 1, r[t]))
d = pd.DataFrame(out, columns=["j", "k", "fall"]); d = d.sort_values(["j", "k"]); d["since"] = d.k - d.groupby("j").k.shift(1); d["sess"] = -1; e = study(d); e.to_parquet(W / "e_drop.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & ~(e.since <= 63)]
f = pd.concat([hits(n)[["j", "k"]] for n in ("trialmiss", "fail1", "fail2", "futil")]).drop_duplicates(); m = e[["j", "k"]].reset_index().merge(f.rename(columns={"k": "kf"}), on="j"); m = m[(m.kf - m.k).between(-3, 1)]; e["miss"] = e.index.isin(m["index"])   # kf <= k: known at the fill; k+1: not yet
m2 = m[m.kf <= m.k]; e["missk"] = e.index.isin(m2["index"]); hs = (1, 5, 21, 63)
for lo, hi in ((-.3, -.2), (-.5, -.3), (-1, -.5)):
    q = e[(e.fall > lo) & (e.fall <= hi)]; line(q[q.missk], f"fall {lo}..{hi} failure known", hs); line(q[~q.miss], f"fall {lo}..{hi} no failure words", hs)
q = e[(e.fall <= -.3)]; print("fall over 30%, no failure words, by year over XBI in 21:", (100 * q[~q.miss].groupby("y").x21.mean()).round(0).to_dict(), q[~q.miss].groupby("y").size().to_dict())
print("failure, by year:", (100 * q[q.missk].groupby("y").x21.mean()).round(0).to_dict(), q[q.missk].groupby("y").size().to_dict())
for lo, hi in ((2e7, 1e8), (1e8, 3e8), (3e8, 2e9)): line(q[~q.miss & (q.mc >= lo) & (q.mc < hi)], f"  no words, evening cap {lo/1e6:.0f}-{hi/1e6:.0f}m", hs)
