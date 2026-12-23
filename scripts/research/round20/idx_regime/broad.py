"""The switch on a wide basket: 25 to 60 liquid stocks with a small tick, bought when the score turns on, all sold when it turns off; a stock leaves early only under its own 100-day average. `broad.py TAG cost lag`."""
import sys; sys.path.insert(0, "."); from sprint import *
tkp = P["tick"].astype("float32"); Uu = F["U"]; r250 = F["rsm"]; val = pd.DataFrame(F["v20"]).where(pd.DataFrame(Uu)).rank(axis=1, pct=True).to_numpy("float32")
UNI = {"any": Uu, "above50": Uu & (C > F["ma50"]), "trend": Uu & (C > F["ma50"]) & (F["ma50"] > F["ma200"]), "strong half": Uu & (C > F["ma50"]) & (r250 > .5)}
KEY = {"strength": r250, "value": val, "low tick": -tkp}
def one(n):
    s, h, u, tc, key, N, ex = n; g = GATES[(s, h)]; q = UNI[u] & (tkp <= float(tc)) & g[:, None]; K = KEY[key]; N = int(N[1:])
    if lag: q, K, g = np.roll(q, lag, 0), np.roll(K, lag, 0), np.roll(g, lag)
    e, T, inv = sim(P, F, q, a, b, key=K, full=True, N=N, eq_w=True, T=None, entry="open", gate=g, gate_exit=True, st=8., tm=None, ma="ma100" if ex == "m" else None, wmax=1 / N, k=k_); return "|".join(n), e.pct_change().fillna(0).to_numpy("float32"), inv.astype("float32"), len(T)
if __name__ == "__main__":
    GT = [(s, h) for s in ("br50", "br+y", "br+y+i", "mix5", "local", "localnoy") for h in ("5/3", "6/4", "8/5")] + [("none", "-"), ("x200", "-"), ("br4", "-")]
    L = [(s, h, u, tc, k, N, ex) for (s, h) in GT for u in UNI for tc in (".004", ".02") for k in KEY for N in ("N25", "N50") for ex in "mn"]; t = time.time(); f = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, L, chunksize=16))
    R = pd.DataFrame({x[0]: x[1] for x in X}, idx[a:b]).astype("float32"); I = pd.DataFrame({x[0]: x[2] for x in X}, idx[a:b]); R.to_parquet(MYD / f"{f}_ret.parquet"); I.to_parquet(MYD / f"{f}_inv.parquet"); print(len(X), "sims", round(time.time() - t), "s")
    A = mets(R.loc["2008":].astype(float)); A["cal"] = A.cagr / A.dd; A["inv"] = I.loc["2008":].mean(); A["e"] = mets(R.loc["2008":"2016"].astype(float)).sh; A["l"] = mets(R.loc["2017":].astype(float)).sh; A[["s", "h", "u", "tc", "k", "N", "ex"]] = [c.split("|") for c in A.index]
    for k in ("s", "h", "u", "tc", "k", "N", "ex"): print(A.groupby(k)[["cagr", "sh", "dd", "cal", "inv", "e", "l"]].median().round(2).to_string(header=k == "s"))
    from an import chain
    B = books(R.index); dl = ~A.s.isin(["none", "x200", "br4"])
    for n, mk in (("dial", dl), ("dial, any or above50", dl & A.u.isin(["any", "above50"])), ("200-day", A.s == "x200"), ("breadth 40%", A.s == "br4"), ("no gate", A.s == "none")):
        k = min(20, int(mk.sum()) // 3); r, p = chain(R.loc[:, mk].astype(float), I.loc[:, mk].astype(float), k); print(line(f"chain {n} best {k}", r), yrs(r), "corr", B[["leaders", "neural", "trend"]].corrwith(r).round(2).tolist())
