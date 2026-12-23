"""The one index-like switch that passed on paper, in the real engine: ranks 46 to 145 by 60-day value traded, 1% each, whole lots, ticks, limit locks; bought at the open after the score turns on, sold at the open after it turns off."""
import sys; sys.path.insert(0, "."); from sprint import *
v60 = pd.DataFrame(F["val"].astype("float32")).rolling(60, min_periods=40).median(); liqd = pd.DataFrame(F["v20"] >= 1e9) & (pd.DataFrame(P["R"]).ffill(limit=20) >= 60); rkv = v60.where(liqd).rank(axis=1, ascending=False).to_numpy("float32")
def one(n):
    s, h, lo, hi_, N, cst, lg = n; g = GATES[(s, h)]; q = (rkv > lo) & (rkv <= hi_) & g[:, None]; K = -rkv
    if lg: q, K, g = np.roll(q, lg, 0), np.roll(K, lg, 0), np.roll(g, lg)
    e, T, inv = sim(P, F, q, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=g, gate_exit=True, st=50., tm=None, ma=None, wmax=1 / N, k=cst); return (s, h, lo, hi_, N, cst, lg), e.pct_change().fillna(0), inv
if __name__ == "__main__":
    from an import chain
    G = [k for k in GATES if k[0] in SETS]; BL = [("none", "-"), ("x200", "-"), ("br4", "-")]
    with ProcessPoolExecutor(3) as ex:
        for lo, hi_, N, cst, lg in ((45, 145, 100, 1., 0), (45, 145, 100, 2., 0), (45, 145, 100, 1., 1), (0, 45, 45, 1., 0), (0, 200, 150, 1., 0)):
            X = list(ex.map(one, [(s, h, lo, hi_, N, cst, lg) for s, h in G + BL], chunksize=4)); R = pd.DataFrame({"|".join(x[0][:2]): x[1] for x in X}); I = pd.DataFrame({"|".join(x[0][:2]): pd.Series(x[2], R.index) for x in X}); d = [c for c in R if c.split("|")[0] in SETS]
            r, p = chain(R[d], I[d], 8, start=2009); print(f"== rank {lo}-{hi_}, {N} slots, cost x{cst:.0f}, late {lg}"); print("  ", line("dial chain 2009-26", r), yrs(r)); print("   all 28 dials, median", mets(R[d]["2009":]).median().round(2).to_dict())
            for c in ("none|-", "x200|-", "br4|-"): print("  ", line(c, R[c]["2009":]))
            if (lo, cst, lg) == (45, 1., 0): r.rename("ret").rename_axis("date").to_csv(MYD / "next100_chain.csv", float_format="%.6f")
