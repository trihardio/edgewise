from shock import *
p = load("2006-01-01"); idx = p["idx"]; Z = shocks(idx); a = int(idx.searchsorted(pd.Timestamp("2008-01-02"))); T = len(idx); R = {}; X = pd.Series(p["X"]); x200 = (X > X.rolling(200).mean()).to_numpy(); C = pd.DataFrame(p["Cf"]); m50 = (C > C.rolling(50, min_periods=45).mean()).to_numpy(); ks5 = [k for k in Z if k != "oil"]; br = p["br"]
for tick in (.006, .004):
    for M in (4, 8):
        m = links(p, Z, "basket", M, tickmax=tick); mu = {k: v & m50 for k, v in m.items()}
        for thr in (2., 2.5):
            for H in (5, 10):
                for lab, mm, g in (("no gate", m, None), ("breadth>.4", m, br > .4), ("breadth>.3", m, br > .3), ("name>50d", mu, None), ("name>50d+br.4", mu, br > .4)):
                    S, ex = signal(Z, mm, thr, H, ks5); r, tr_, inv, turn = sim(p, S, a, T - 1, N=6, exit=ex, gate=g, full=True); R[tick, M, thr, H, lab] = r; q = met(r); k = tr_.iloc[:, 4] / tr_.iloc[:, 3] - 1
                    print(f"t{tick} M{M} z{thr} H{H:<2} {lab:<14}{q[0]:5.1f}%/y S{q[1]:.2f} dd{q[2]:.0f} inv {inv.mean():.2f} n{len(k)} avg {100 * k.mean():+.2f}", " ".join(f"{y}:{v}" for y, v in years(r).items()), flush=True)
pd.DataFrame({"|".join(map(str, k)): v for k, v in R.items()}).to_parquet(D / "s2_rets.parquet"); log("s2_grid", len(R), "shock book with market and name gates")
