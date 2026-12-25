"""When does a failed trial fall further? Open to close of the first session, then sessions 2-5, 6-10, 11-21, 22-42, by size of the opening gap; union of all wordings, first in 63 sessions, not an earnings release."""
from t3_miss import *
e = U_(ev("trialmiss+fail1+fail2")); f = e[~(e.since <= 63) & ~e.er].copy(); f["pa"] = f.p * np.exp(f.gap)
def leg(q, a, b): return (1 + q[f"r{b}"]) / (1 + q[f"r{a}"]) - 1 if a else q[f"r{b}"]
def bl(q, a, b): return ((1 + q[f"r{b}"] - q[f"x{b}"]) / (1 + q[f"r{a}"] - q[f"x{a}"]) - 1) if a else q[f"r{b}"] - q[f"x{b}"]
f.to_parquet(W / "e_union.parquet"); print("events", len(f), "press", f.press.mean().round(2), "op", f.op.mean().round(2))
for nm, m in (("all", f.gap < 9), ("gap<-50%", f.gap < np.log(.5)), ("gap -50..-20%", f.gap.between(np.log(.5), np.log(.8))), ("gap -20..-5%", f.gap.between(np.log(.8), np.log(.95))), ("gap>-5%", f.gap > np.log(.95)), ("gap<-20% price>=1", (f.gap < np.log(.8)) & (f.pa >= 1)), ("gap<-20% price<1", (f.gap < np.log(.8)) & (f.pa < 1)), ("gap<-20%, src Yahoo", (f.gap < np.log(.8)) & (SRC[f.j.values] == 1))):
    q = f[m]; s = f"{nm:20s} n{len(q):4d} |"
    for a, b in ((0, 1), (1, 3), (3, 5), (5, 10), (10, 21), (21, 42), (42, 63)): v = leg(q, a, b) - bl(q, a, b); u, t, _ = cm(v, q.k) if len(q) >= 30 else (v.mean(), v.mean() / v.std() * len(q) ** .5, 0); s += f" {a}-{b}: {100 * u:+.1f}({t:+.1f}) md{100 * v.median():+.1f}"
    print(s)
new = f[~f.src.str.contains("trialmiss")]; line(f[f.src.str.contains("trialmiss")], "old wording", (1, 5, 21, 63)); line(new, "only the new wordings", (1, 5, 21, 63)); line(new[new.gap < np.log(.8)], "  new, gap<-20%", (1, 5, 21, 63))
z = f[f.gap < np.log(.8)].sort_values("r21"); z["sym"] = np.load(F19 / "meta.npz")["YS"][z.j]; z["d"] = days[z.k]; print(z[["sym", "d", "et", "p", "gap", "op", "r1", "r5", "r21", "x21", "fee"]].iloc[np.r_[0:8, -6:0]].round(2).to_string())
