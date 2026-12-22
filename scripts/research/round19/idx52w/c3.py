"""The rolling proof over every version tried (g1-g4), then g4 alone at 2x costs and with orders one session late (choices remade on those numbers)."""
from chain import *
def rd(fs): return [pd.concat([pd.read_parquet(ME / f"data/{f}_{x}.parquet") for f in fs.split(",")], axis=1) for x in ("ret", "inv")]


def plateau(X, I, idx, first=2011, sw=.007):
    """One version a year from grid 4: the best sum of average trailing Sharpe per setting, so a lucky corner cannot win."""
    N = np.array([c.split("|") for c in X.columns]); x = X.to_numpy(float); yr = idx.year.to_numpy(); out = pd.Series(0., idx[yr >= first]); pick = {}; p = None
    for y in range(first, yr[-1] + 2):
        s = pd.Series(score(x[yr < y], "sharpe")); c = int(sum(s.groupby(N[:, i]).transform("mean") for i in range(N.shape[1])).idxmax()); pick[y] = X.columns[c]
        if y > yr[-1]: break
        r = x[yr == y][:, c].copy(); i0 = np.where(yr == y)[0][0] - 1
        if p is not None and p != c: r[0] -= sw * (I.iloc[i0, p] + I.iloc[i0, c])
        out[idx[yr == y]] = r; p = c
    return out, pick


if __name__ == "__main__":
    for fs in ("g1,g2,g3,g4", "g4", "g4k2", "g4lag"):
        R, I = rd(fs); idx = R.index; Z = parks(idx); n = np.array(R.columns); X0, I0 = R.to_numpy(float), I.to_numpy(float); print(f"== {fs}: {len(n)} versions")
        for p in ("none", "rp", "third") if fs != "g4" else ("none", "rp", "third", "gold", "usd"):
            X = over(X0, I0, *Z[p], pcost=.006 if fs == "g4k2" else .003); w = .014 if fs == "g4k2" else .007
            for how, K in (("sharpe", 1), ("sharpe", 40), ("calmar", 1), ("calmar", 40), ("cagr", 1), ("cagr", 40)) if p == "none" else (("sharpe", 1), ("sharpe", 40)): show(f"{p} {how} top{K}", chain(X, I0, idx, how, K, sw=w)[0])
            if fs != "g1,g2,g3,g4":
                r, pk = plateau(pd.DataFrame(X, idx, n), I, idx, sw=w); show(f"{p} plateau", r)
                if p == "none": print("  ", pk)
                if fs == "g4" and p in ("none", "rp"): r.rename("ret").to_csv(ME / f"out/plateau_{p}.csv")
