"""New buys of the leaders book stopped while rupiah yields rise or the rupiah falls, on top of round 19's breadth gate. `veto.py TAG cost lag`."""
import sys; sys.path.insert(0, "."); from sprint import *
VT = {"no": None}; _, Y2, _, _ = __import__("rg").load()
for n in (20, 60, 120):
    yy, ii = rank(-Y2.ID10.diff(n)), rank(-Y2.IDR.pct_change(n, fill_method=None))
    for th in (.2, .33, .45): VT |= {f"y{n}<{th}": yy < th, f"i{n}<{th}": ii < th, f"or{n}<{th}": (yy < th) | (ii < th), f"mean{n}<{th}": (yy + ii) / 2 < th}
VG = {k: (np.zeros(len(idx), bool) if v is None else v.reindex(idx).fillna(False).to_numpy()) for k, v in VT.items()}
BASEG = {"none": GATES[("none", "-")], "br4": GATES[("br4", "-")], "br505/3": GATES[("br50", "5/3")]}


def one(n):
    g0, vt, c, N, tm, nc = n; g = BASEG[g0] & ~VG[vt]; q, K = CAND[c]; q = q & (r5 < .2) if nc == "nc" else q; q = q & g[:, None]; N = int(N[1:])
    if lag: q, K, g = np.roll(q, lag, 0), np.roll(K, lag, 0), np.roll(g, lag)
    e, T, inv = sim(P, F, q, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=g, st=5., tm=float(tm[1:]), wmax=1 / N, k=k_); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), len(T)


if __name__ == "__main__":
    L = [x for x in itertools.product(BASEG, VT, ("lead", "fast"), ("N5", "N10", "N15"), ("t2.5", "t3.5"), ("any", "nc"))]; t = time.time(); f = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=16))
    R = pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]); I = pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]); R.to_parquet(MYD / f"{f}_ret.parquet"); I.to_parquet(MYD / f"{f}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s")
    A = mets(R.loc["2008":].astype(float)); A["cal"] = A.cagr / A.dd; A["inv"] = I.loc["2008":].mean(); A["e"] = mets(R.loc["2008":"2016"].astype(float)).sh; A["l"] = mets(R.loc["2017":].astype(float)).sh; A[["g", "v", "c", "N", "tm", "nc"]] = [c.split("|") for c in A.index]
    print(A[A.c == "lead"].groupby("v")[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).sort_values("sh").to_string())
    print(A[(A.c == "lead")].groupby(["g", A.v == "no"])[["cagr", "sh", "dd", "cal", "inv"]].median().round(2).to_string())
