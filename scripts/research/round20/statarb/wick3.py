from core import *
E_ = pd.read_parquet(D/"wick2.parquet")
def m_(a, c): g = a.groupby(a.t//24)[c].mean(); return f"{a[c].mean()*1e4:5.0f}/{g.mean()*1e4:4.0f}({g.mean()/g.std()*len(g)**.5:4.1f},{len(g)})"
yr = lambda q, c: " ".join(f"{str(y)[2:]}:{g.mean()*1e4:.0f}" for y, g in q[c].groupby(YR[q.t]))
for m in (5, 7, 10):
    for sd in (1, -1):
        q = E_[(E_.m == m) & (E_.sd == sd)]
        for a, b in ((1, 1), (2, 5), (6, 20), (21, 999)): w = q[(q.n >= a) & (q.n <= b)]; print(m, "buy " if sd > 0 else "sell", f"n{a}-{b}", len(w), "H1", m_(w, "x1"), "H4", m_(w, "x4"), "|", yr(w, "x1"))
print("idiosyncratic (n<=3), m=7: thirds of facts, H4")
for sd in (1, -1):
    q = E_[(E_.m == 7) & (E_.sd == sd) & (E_.n <= 3)]
    for f in ("rk", "sig", "age", "r4", "r24", "r168", "f24", "alt24"):
        c = q[f].quantile([1/3, 2/3]).to_numpy(); s = [m_(q[k], "x4")+" "+m_(q[k & (YR[q.t] >= 2024)], "x4") for k in (q[f] <= c[0], (q[f] > c[0]) & (q[f] <= c[1]), q[f] > c[1])]; print("buy " if sd > 0 else "sell", f"{f:6s}", f"{c[0]:.3g},{c[1]:.3g}", " | ".join(s))
