"""Is the repaired main-contract series as good as real single contracts (2019 on)?"""
from base import *
z = Z.cn_panel(); r, roll = z["r"], z["roll"]
print("prod | corr daily raw, repaired | gap a year raw, repaired | corr of 63-day sums raw, repaired | repairs a year, real rolls a year")
for p in list(OLD11) + list(METALS) + ["P", "OI", "RM", "I", "HC"]:
    raw, fix, hit = cn_cont(p); a = r[p]["2019-06":].dropna(); q = pd.concat([a, raw, fix], axis=1).dropna().set_axis(["a", "r", "f"], axis=1); s = q.rolling(63).sum().dropna(); n = len(q) / 244
    print(f"{p:3s} {q.a.corr(q.r):.2f} {q.a.corr(q.f):.2f} | {100*(q.r-q.a).mean()*244:6.1f} {100*(q.f-q.a).mean()*244:6.1f} | {s.a.corr(s.r):.2f} {s.a.corr(s.f):.2f} | {hit[q.index].sum()/n:.1f} {roll[p].reindex(q.index).sum()/n:.1f}")
