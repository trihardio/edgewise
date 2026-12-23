from shock import *
p = load("2006-01-01"); idx = p["idx"]; Z = shocks(idx); a = int(idx.searchsorted(pd.Timestamp("2008-01-02"))); T = len(idx); R = {}; g = p["br"] > .4; ks5 = [k for k in Z if k != "oil"]
print("shocks over 2 a year", (Z > 2).groupby(idx.year).sum().T.to_string())
for mode in ("basket", "learned"):
    for M in (3, 5):
        m = links(p, Z, mode, M)
        for thr in (1.5, 2., 2.5):
            for H in (3, 5, 10, 20):
                S, ex = signal(Z, m, thr, H); r, tr_, inv, turn = sim(p, S, a, T - 1, N=6, exit=ex, full=True); R[mode, M, thr, H, "all"] = r; q = met(r); x = (tr_.got / tr_.paid - 1) if hasattr(tr_, "got") else None
                print(f"{mode:<8}M{M} z{thr} H{H:<2} {q[0]:5.1f}%/y S{q[1]:.2f} dd{q[2]:.0f} inv {inv.mean():.2f}", " ".join(f"{y}:{v}" for y, v in years(r).items()), flush=True)
pd.DataFrame({"|".join(map(str, k)): v for k, v in R.items()}).to_parquet(D / "s1_rets.parquet"); log("s1_grid", len(R), "overnight commodity shock book, first grid")
