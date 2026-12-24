"""West: every version as a small book (ranked against each other, ranked inside the group, or each on its own trend), then the yearly choice from earlier years only."""
from sig import *
A20 = RS / "round20/macro_new/data"; A21 = RS / "round21/physical_weekly/data"
def own(px, r, k):
    """Each market on its own sign, not against the others."""
    v = vol(r); cs = r.fillna(0).cumsum().where(px.notna()); F = {}
    for d in (21, 63, 126, 252): F[f"trend {d}"] = ((cs - cs.shift(d)) / v / np.sqrt(d / 252)).clip(-2, 2)
    F["trend blend"] = sum(F[f"trend {d}"] for d in (21, 63, 126, 252)) / 4
    for a, b in ((8, 32), (16, 64), (32, 128), (64, 256)): F[f"averages {a} {b}"] = ((cs.ewm(span=a).mean() - cs.ewm(span=b).mean()) / v * np.sqrt(252 / b) * 1.5).clip(-2, 2)
    for d in (20, 50, 100, 250): hi, lo = cs.rolling(d).max(), cs.rolling(d).min(); F[f"channel {d}"] = ((cs - lo) / (hi - lo) * 4 - 2).clip(-2, 2).ewm(span=max(d // 10, 3)).mean()
    k21 = k.rolling(21, min_periods=5).mean(); ky = k.rolling(252, min_periods=150).mean(); F["carry"] = (k21 / v * 2).clip(-2, 2); F["carry a year"] = (ky / v * 2).clip(-2, 2); F["carry less own year"] = ((k21 - ky) / v * 2).clip(-2, 2)
    ss = k21 - sum(k21.shift(252 * j) for j in (1, 2, 3)) / 3; F["carry less same season"] = (ss / v * 2).clip(-2, 2); F["trend and carry agree"] = F["trend 252"].where(np.sign(F["trend 252"]) == np.sign(F["carry less same season"]), 0)
    m5 = pd.DataFrame({c: cs[[q for q in cs if SEC[q] == SEC[c]]].mean(axis=1) for c in cs}); F["group trend 126"] = ((m5 - m5.shift(126)) / v / np.sqrt(.5)).clip(-2, 2); return {a: b.where(px.notna()) for a, b in F.items()}
def stocks(ix):
    """Goods in store and in ships, read on the day they were out: grain exports (rounds 20 and 21), gas against the weather, LME copper stock, oil reports, farm balance sheets."""
    F = {}; X = pd.read_pickle(A21 / "crops.pkl")
    for k in ("blend insp", "blend all sales"): f = X[k].reindex(ix); f["SOYMEAL"] = f["SOYOIL"] = f.SOYBEAN; F[f"stocks|grain {k[6:]}"] = f
    e = pd.read_parquet(A20 / "esr_signal.parquet").reindex(ix); F["stocks|export sales 8 crops"] = e; g = pd.read_parquet(A20 / "ng_comp.parquet").reindex(ix); F["stocks|gas"] = g.rename(columns={"f": "GAS_US"}).clip(-2, 2)
    l = pd.read_parquet(A20 / "lme.parquet")["Cu"]["stock"].dropna(); q = np.log(l)
    for d in (21, 63, 252): u = -(q - q.shift(d)).shift(1); F[f"stocks|copper {d}"] = (u / u.abs().rolling(750, min_periods=200).mean().shift(1)).clip(-2, 2).reindex(ix, method="ffill", limit=7).to_frame("COPPER")
    w = pd.read_parquet(A20 / "wasde.parquet"); w.to_pickle(D / "wasde_look.pkl"); return F
def pool(F, ret, cost, kind):
    o = {}
    for n, f in F.items():
        W = size(f if kind == "own" else rank(f, by=SEC if kind == "group" else None), ret)["1986":]; o[f"{kind}|{n}"] = (W.astype("float32"), run(W, ret, cost, 1), run(W, ret, cost, 2))
    return o
def choose(P, first=1995, minyrs=4, share=1/3, key=None, seed=None, last=2026):
    ix = next(iter(P.values()))[0].index; O = pd.DataFrame(0., ix, C); picks = {}; rng = np.random.default_rng(seed)
    for yr in range(first, last + 1):
        sc = {}
        for k, (W, y, y2) in P.items():
            z = y2[:f"{yr - 1}-12-28"]; nz = np.flatnonzero(z.to_numpy())
            if len(nz) > 252 * minyrs * .85: sc[k] = sr(z.iloc[nz[0]:])
        n = max(1, int(np.ceil(len(sc) * share))) if sc else 0; ok = [k for k in sorted(sc, key=sc.get, reverse=True) if sc[k] > 0][:n] if seed is None else list(rng.choice(sorted(sc), n, replace=False)); picks[yr] = ok
        for k in ok: W = P[k][0].loc[str(yr)]; O.loc[W.index, W.columns] += W.to_numpy() / len(ok)
    return O, picks
def book(nm, W, r, cost, **a):
    q = scale(W, r, cost, **a); y, y2 = live(run(q, r, cost, 1)), run(q, r, cost, 2); line(nm, y, y2, q); log("book", nm, y, y2[y.index[0]:]); return q, y
if __name__ == "__main__":
    m, px, r, k, s = panel(); cost = costs(m, px.index, C); F = signals(px, r, k, s); O = own(px, r, k); S = stocks(px.index)
    P = pool(F, r, cost, "all") | pool(F, r, cost, "group") | pool(O, r, cost, "own") | pool(S, r, cost, "own")
    for n, (W, y, y2) in P.items():
        if n.startswith("own"): line(n[4:], y, y2, W); y = live(y); log("own", n[4:], y, y2[y.index[0]:])
    print(len(P), "versions"); pd.to_pickle(P, D / "pool.pkl")
