"""Index weight of every member at each month-end by the published rule (two caps at the quarterly reference day, drift in between), and who fell under 0.10% at two month-ends in a row. -> data/low.parquet"""
from wl import *
EX = {t: n for n, t in enumerate(XS)}; AL = {"CTRP": "TCOM", "LBTYA": "LBTYK", "FOXA": "FOXA"}
def mval(s):
    """market value of each member at close s (nan when unknown)"""
    v = value(s); q = ps(s); out = np.full(K, np.nan)
    for n in np.flatnonzero(M[s]):
        j = nj[n]; x = v[int(j)] if j == j and j >= 0 else np.nan; t = AL.get(key[n].split("|")[0], key[n].split("|")[0]); t = nm[n] if t not in EX else t
        if not np.isfinite(x) and t in EX: x = XM[q, EX[t]]
        out[n] = x
    return out
def cap(w, hi=.24, to=.20, grp=.48, gto=.40):
    w = w / np.nansum(w)
    for _ in range(20):
        a = w > hi
        if a.any(): w = np.where(a, to, w * (1 - to * a.sum()) / np.nansum(w[~a]))
        b = w > .045
        if np.nansum(w[b]) > grp: f = gto / np.nansum(w[b]); w = np.where(b, np.maximum(w * f, .045), w); w = np.where(b, w, w * (1 - np.nansum(w[b])) / np.nansum(w[~b]))
        if np.nanmax(w) <= hi and np.nansum(w[w > .045]) <= grp: break
    return w
me = [t for t in range(ix("2011-12-15"), T) if t == T - 1 or days[t].astype("datetime64[M]") != days[t + 1].astype("datetime64[M]")]
if __name__ == "__main__":
    fac = np.ones(K); rows = []; W = {}; miss = {}
    for s in me:
        v = mval(s); mo = int(str(days[s])[5:7]); miss.setdefault(str(days[s])[:4], []).append(int((M[s] & ~np.isfinite(v)).sum()))
        if mo in (2, 5, 8, 11): w = cap(v); fac = np.where(np.isfinite(w) & (v > 0), w / (v / np.nansum(v)), 1.)      # caps take effect mid next month: within a rounding error for the smallest
        w = v * fac; W[s] = w / np.nansum(w)
    print("members without a value by year", {k: round(np.mean(x), 1) for k, x in miss.items()})
    ev = events(); rem = ev[(ev.side == "rem") & (ev.kind == "swap") & (ev.a > 25)]
    for p_, s in zip(me[:-1], me[1:]):
        lo = np.flatnonzero((W[p_] < .001) & (W[s] < .001) & M[s])
        for n in lo: rows.append((s, n, nm[n], W[p_][n] * 1e4, W[s][n] * 1e4))
    f = pd.DataFrame(rows, columns=["s", "n", "t", "w1", "w2"]); f["d"] = [str(days[s])[:10] for s in f.s]; f.to_parquet(D / "low.parquet"); np.savez(D / "W.npz", s=np.array(list(W)), W=np.array(list(W.values())))
    print("flagged", len(f), "in months", f.s.nunique()); print(" ".join(f"{d[2:7]}:" + ",".join(f"{r.t}{r.w2:.1f}" for r in g.itertuples()) for d, g in f.groupby("d")))
    print("REMOVED DURING THE YEAR")
    for r in rem.itertuples():
        s = [x for x in me if x < r.a][-2:]; w = [W[x][r.n] * 1e4 if r.n >= 0 else np.nan for x in s] if len(s) == 2 else []; print(r.ann.date() if hasattr(r.ann, "date") else r.ann, r.t, "deal" if r.deal else "", "weights bp", np.round(w, 1), end=" | ")
