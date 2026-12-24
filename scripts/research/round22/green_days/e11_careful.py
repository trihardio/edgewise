"""Books hired by what is left after a cut for luck made with that January's data only (lowest of: shrunk for few years and by half for hindsight, mean less 1.75 standard errors), not by past Sharpe.
Rolling result, then the lives ahead; round 21's accounts in the same lives."""
from e10_expect import *


def careful(R, y, pool, top, by="ratio", same=.7, place_max=None):
    h = R.loc[:f"{y-1}-12-31", pool]; n = h.notna().sum() / 365; h = h.loc[:, n >= .99]; n = n[h.columns]; m = np.minimum(h.mean(), h[f"{y-5}-01-01":].mean()) * 365; vol = h[f"{y-5}-01-01":].rolling(5).sum().std() * 73 ** .5; c0 = np.where(PL[h.columns] == "cr", 0, CASH)
    a = c0 + (m - c0) * n / (n + 2) * .5; b = m - 1.75 * h.rolling(5).sum().std() * 73 ** .5 / n ** .5; p = np.minimum(a, b); s = (p - c0) / vol.clip(lower=.03) if by == "ratio" else p; s = s[p > c0]
    C = h.resample("W").sum(min_count=1).corr(min_periods=26); out = []
    for q in s.sort_values(ascending=False).index:
        if all(not C.loc[q, z] > same for z in out) and (place_max is None or sum(PL[z] == PL[q] for z in out) < place_max): out.append(q)
        if len(out) == top: break
    return out, p[out]


def edge(R, y, ns, p, g, cap=None):
    """Most planned return per unit of swing (long only), then up to the money."""
    k = np.where(PL[ns] == "cr", 0, CASH); return weights(R, y, ns, p - k, "sharpe", g, cap, k0=0.)


POOLS = {"all": REAL, "hedged": HP, "both": None}
def book(y, nm, by, how, g, tops=(6, 12, 24), pm=None):
    q = []
    for p in ((REAL, HP) if nm == "both" else (POOLS[nm],)):
        for t in tops:
            ns, pl = careful(R2, y, p, t, by, place_max=pm)
            if not ns: continue
            q.append((edge(R2, y, ns, pl, g) if how == "edge" else weights(R2, y, ns, pl, how, g)).to_dict())
    return pd.DataFrame(q).fillna(0).mean() if q else pd.Series({"carry3": 0.})


if __name__ == "__main__":
    rows, L, X = {}, {}, {}
    G3 = (3., 1.5)
    for nm in ("all", "hedged", "both"):
        for by in ("ratio", "plan"):
            for how in ("erc", "half", "money", "edge"):
                for g, gn in ((2., "2"), (G3, "3+")):
                    k = f"{nm} {by} {how} {gn}"; W = {y: book(y, nm, by, how, g) for y in range(2022, 2027)}; x = chain(R2, W, g); X[k] = x; s = green(x, True); w = book(2027, nm, by, how, g); w = w[w * money(w.index, g) > .002]; f = lives(w, g, N=1500); rows[k] = {c: s[c] for c in ("yr", "sr", "dd", "day", "week", "month", "wd", "years")} | {"n27": len(w), "sr23": green(x["2023":])["sr"], "p_yr": f["a year"], "p_day": f["green days"], "p_wk": f["weeks"][:2], "p_mo": f["months"][:2], "p_fall": f["worst fall"], "half": f["half"]}
    t = pd.DataFrame(rows).T; t.to_csv(H / "data/e11.csv"); print(t.map(lambda v: v if isinstance(v, str) else round(v, 1)).to_string())
    pd.DataFrame(X).to_parquet(H / "data/careful.parquet"); A = json.load(open(H.parents[1] / "round21/portfolio/accounts.json"))
    for a in ("steady", "aggressive", "moonshot"):
        w = pd.Series(A[a]["units"]); g = sum(w[n] * G[n] for n in w.index if PL[n] == "cr") / A[a]["money"]["cr"]; gg = (g, float(A[a]["us_size"])); L[f"r21 {a}"] = lives(w, gg)
        L[f"r21 {a}, tested"] = lives(w, gg, "tested", N=1500)
    print(pd.DataFrame(L).T.to_string())
