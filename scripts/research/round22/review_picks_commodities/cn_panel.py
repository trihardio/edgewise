"""Reviewer's own China panel from the raw single contracts (lab's Sina download, nothing else of the lab).
Contract choice at close t uses open interest of t, is traded at close t+1. Returns: close to close of the contract really held."""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; L = H.parent / "picks_commodities/data/cn"
def tick(x):  # largest step that fits 99.5% of traded closes, per year
    o = {}
    for y, g in x[x.v > 0].groupby(x.d.dt.year):
        z = np.rint(g.c.to_numpy(float) * 100).astype(int)
        o[y] = next(t for t in (2000, 1000, 500, 200, 100, 50, 20, 10, 5, 2, 1) if (z % t == 0).mean() > .995 or t == 1) / 100
    return o
def one(p):
    x = pd.read_parquet(L / f"{p}.parquet"); q = dict(rows=len(x), dup=int(x.duplicated(["d", "k"]).sum()), zero=int((x.c <= 0).sum()), wk=int((x.d.dt.day_of_week > 4).sum()))
    x = x[(x.c > 0) & (x.d.dt.day_of_week < 5)].drop_duplicates(["d", "k"]).reset_index(drop=True)
    C, V, P, Hi, Lo = (x.pivot(index="d", columns="k", values=a).sort_index().astype(float) for a in "cvphl")
    ix = C.index; ks = C.columns.to_numpy(); m = (ix.year * 12 + ix.month).to_numpy()
    oi = P.fillna(0).to_numpy(); pick = np.full(len(ix), -1); cur = -1
    for i in range(len(ix)):
        ok = (ks - m[i] >= 2) & (oi[i] > 0) & np.isfinite(C.to_numpy()[i])
        if cur >= 0: ok &= ks >= ks[cur]
        if ok.any(): cur = int(np.where(ok, oi[i], -1).argmax())
        elif cur >= 0 and ks[cur] - m[i] < 1: cur = -1 if not ok.any() else cur
        pick[i] = cur
    held = np.r_[-1, pick[:-1]]                       # held after the close of day i (chosen at close i-1)
    c = C.ffill(limit=5).to_numpy(); R = c[1:] / c[:-1] - 1; R = np.vstack([np.full(len(ks), np.nan), R])
    n = len(ix); a = np.arange(n); hp = np.r_[-1, held[:-1]]
    g = lambda M, k: np.where(k >= 0, M[a, np.maximum(k, 0)], np.nan)
    r = g(R, hp)
    # neighbours of the held contract for the curve: the next later month with real interest
    nx = np.full(n, -1)
    for i in range(n):
        if hp[i] < 0: continue
        w = np.where((ks > ks[hp[i]]) & (oi[i - 1] > 0) & np.isfinite(R[i]))[0]
        if len(w): nx[i] = w[oi[i - 1][w].argmax()]
    rn = g(R, nx); ck, cn = g(c, hp), g(c, nx); gap = np.where(nx >= 0, ks[np.maximum(nx, 0)] - ks[np.maximum(hp, 0)], np.nan)
    v, h, l = V.fillna(0).to_numpy(), Hi.to_numpy(), Lo.to_numpy()
    out = pd.DataFrame(dict(r=r, rn=rn, carry=np.log(ck / cn) / gap * 12, px=g(c, held), vol=g(v, pick), lock=(g(h, held) == g(l, held)) | (g(v, held) == 0), roll=(held != hp) & (hp >= 0) & (held >= 0),
                            k=np.where(held >= 0, ks[np.maximum(held, 0)], 0)), index=ix)
    t = tick(x); out["tick"] = [t.get(y, np.nan) for y in ix.year]; out["tick"] = out.tick.ffill().bfill(); q["tick"] = t; q["last"] = str(ix[-1])[:10]; q["maxabs"] = round(float(np.nanmax(np.abs(r))), 3); return out, q
if __name__ == "__main__":
    Z, Q = {}, {}
    for f in sorted(L.glob("*.parquet")): Z[f.stem], Q[f.stem] = one(f.stem)
    pd.to_pickle(Z, H / "data/cn_mine.pkl"); q = pd.DataFrame(Q).T; print(len(Z), "products; dup", q.dup.sum(), "zero", q.zero.sum(), "weekend", q.wk.sum()); print(q["last"].value_counts().head(6).to_dict())
    print({p: [t[min(t)], t[max(t)]] for p, t in q.tick.items()}); print(q.maxabs.sort_values().tail(12).to_dict())
    A = pd.DataFrame({p: z.r for p, z in Z.items()}); print("days by year", A.notna().any(axis=1).groupby(A.index.year).sum().to_dict()); print("flat share", ((A == 0).sum(axis=1).groupby(A.index.year).sum() / A.notna().sum(axis=1).groupby(A.index.year).sum()).round(3).to_dict())
