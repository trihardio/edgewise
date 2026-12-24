"""Which filing moves a small company afterwards: first of its kind in 63 sessions, return minus stocks of the same size (g) and minus IWM (x), two eras"""
from lib22 import *
e = pd.read_parquet(W / "ev_small.parquet", columns=["j", "k", "p", "mc", "dv20", "x21", "g21", "x63", "g63", "x126", "g126", "y"]); fl = pd.read_parquet(W / "flags.parquet"); o = []
for t, q in fl.groupby("t"):
    q = fresh(q, 63)
    if len(q) < 80: continue
    q = q.merge(e, on=["j", "k"]); q = q[(q.p >= 1)]
    for bn, lo, hi in (("15-50m", 1.5e7, 5e7), ("50-300m", 5e7, 3e8), ("300m-2bn", 3e8, 2e9), ("50m-2bn", 5e7, 2e9)):
        b = q[(q.mc >= lo) & (q.mc < hi)]; r = {"t": t, "band": bn, "n": len(b)}
        for h in (21, 63, 126): mu, tt, _ = cm(b[f"g{h}"], b.k); r[f"g{h}"], r[f"t{h}"] = mu * 100, tt; r[f"x{h}"] = cm(b[f"x{h}"], b.k)[0] * 100
        for nm, m in (("a", b.y <= 2018), ("b", b.y > 2018)): mu, tt, _ = cm(b.g63[m], b.k[m]); r["g63" + nm], r["t63" + nm] = mu * 100, tt
        r["med63"] = b.g63.median() * 100; o.append(r)
o = pd.DataFrame(o).round(2); o.to_csv(W / "scan1.csv", index=False)
s = o[(o.band == "50m-2bn") & (o.n > 100)].sort_values("t63"); col = ["t", "n", "g21", "g63", "t63", "x63", "g63a", "g63b", "g126", "med63"]
print(s[col].head(28).to_string(index=False)); print(s[col].tail(16).to_string(index=False))
