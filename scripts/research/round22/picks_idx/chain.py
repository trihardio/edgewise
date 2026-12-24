"""Rolling proof: each January the best versions of rank.py on all earlier years, three picks a day for the next year, against the app's first three, the average liquid stock and random strong names."""
from rank import *
Y0, Y1 = 2013, 2026; D1 = days[T0:]; YR = D1.year.to_numpy(); MO = (YR * 12 + D1.month.to_numpy() - 1); 
def monthly(x, k=None):
    """Mean of each month; a day without a pick is cash (0)."""
    x = np.nan_to_num(x) if k is None else x; u, inv = np.unique(MO, return_inverse=True); return np.stack([np.bincount(inv, r, len(u)) for r in np.atleast_2d(x)]) / np.bincount(inv, minlength=len(u)), u
def pick_versions(out, K, how="t", hs=(0, 1, 2)):
    """{year: indices of the K best versions on finished results before 1 January}."""
    P = {}
    for Y in range(Y0, Y1 + 1):
        a = np.searchsorted(YR, Y) - 22; s = 0.
        for h in hs:
            m, u = monthly(np.where(np.arange(len(YR)) < a, out[:, h], 0.)); k = u < Y * 12; m = m[:, k]; s = s + (m.mean(1) / (m.std(1) + 1e-9) if how == "t" else m.mean(1) / m.mean(1).std())
        P[Y] = np.argsort(-s, kind="stable")[:K]
    return P
def votes(M, P, S, extra=None):
    """Each chosen version names three stocks; the three with most votes win (ties: neural rank). Days on which more than half of the versions stay out have no pick."""
    o = np.full((T - T0, 3), -1)
    for Y, vs in P.items():
        k = np.flatnonzero(YR == Y); V = np.zeros((len(k), N), "float32"); out = np.zeros(len(k))
        for v in vs:
            t = top(S[VERS[v][0]][k], mask(M, VERS[v])[k]); out += t[:, 0] < 0
            for c in range(3): r = np.flatnonzero(t[:, c] >= 0); V[r, t[r, c]] += 1
        x = V + .5 * np.nan_to_num(M["n"][k]); o[k] = np.where((out > len(vs) / 2)[:, None], -1, top(np.where(V > 0, x, np.nan), V > 0))
    return o
def tm(d):
    """t of the monthly means of a daily series (NaN days left out)."""
    k = np.isfinite(d) & (YR >= Y0); m = pd.Series(d[k]).groupby(MO[k]).mean(); return m.mean() / m.std() * len(m) ** .5
def report(name, r, ref, h):
    k = YR >= Y0; x, y = r[k], ref[k]; b = np.isfinite(x) & np.isfinite(y); yr = pd.Series(100 * x).groupby(YR[k]).mean()
    return dict(name=name, h=h, days=int(np.isfinite(x).sum()), up=100 * np.nanmean(x[np.isfinite(x)] > 0), mean=100 * np.nanmean(x), med=100 * np.nanmedian(x), t=tm(r), vs_old=100 * np.mean(x[b] - y[b]), t_old=tm(r - ref), exbest=100 * np.nanmean(x[~np.isin(YR[k], yr.idxmax())]), years=" ".join(f"{q:.1f}" for q in yr))
if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 120); M = load(); z = np.load(D / "grid.npz"); out, old, rnd = z["out"], z["old"], z["rnd"]; S = {n: score(M, w) for n, w in SCORE.items()}; rows = []
    P1, P20, P100 = pick_versions(out, 1), pick_versions(out, 20), pick_versions(out, 100); print({Y: VERS[p[0]] for Y, p in P1.items()}); np.savez(D / "chosen.npz", **{str(y): p for y, p in P20.items()})
    o1, o20, o100 = votes(M, P1, S), votes(M, P20, S), votes(M, P100, S); gen = np.random.default_rng(0); np.savez(D / "top_new.npz", o20=o20, o100=o100, o1=o1); strong = (M["c"] >= .8) & M["liq"]; rs = np.where(strong, gen.random(strong.shape), np.nan)
    ot = oldtop(M); lo = top(-M["pos"], M["listed"] & M["liq"]); fi = top(-M["pos"], M["fired"] & M["liq"])
    for a, h in enumerate(HS):
        f = M[f"f{h}"]; g = M[f"o{h}"]; rows += [report("app's first three", old[a], old[a], h), report("app's first three liquid", res(lo, f), old[a], h), report("app's first three fired", res(fi, f), old[a], h), report("random liquid stock", rnd[a], old[a], h), report("three random from the strongest fifth", res(top(rs, strong), f), old[a], h),
                 report("new, 1 version", res(o1, f), old[a], h), report("new, 20 vote", res(o20, f), old[a], h), report("new, 100 vote", res(o100, f), old[a], h), report("new, 20 vote, 2x costs", res(o20, M[f"f{h}_2x"]), res(ot, M[f"o{h}_2x"]), h)]
    r = pd.DataFrame(rows); r.to_csv(D / "chain.csv", index=False); print(r.drop(columns="years").round(2).to_string(index=False)); print(r[["name", "h", "years"]].query("h == 20").to_string(index=False))
