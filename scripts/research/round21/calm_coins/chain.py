"""Rolling yearly choice from the grid, and the random-coin control."""
from lib import *

G = pd.concat([pd.read_parquet(f) for f in sorted((HERE / "data").glob("grid_*.parquet"))], axis=1)
G = G[G.index >= "2020-07-01"]
Rn = pd.concat([pd.read_parquet(f) for f in sorted((HERE / "data").glob("rand_*.parquet"))], axis=1)
Rn = Rn[Rn.index >= "2020-07-01"]
Rn.columns = [str(c) for c in Rn]


def chain(X, n=1, key="sr"):
    out, pk = [], {}
    for y in range(2022, 2027):
        p = X[X.index.year < y]
        sc = p.mean() / p.std() if key == "sr" else np.log1p(p).mean()
        top = sc.nlargest(n).index
        pk[y] = list(top[:1])
        out.append(X.loc[X.index.year == y, top].mean(axis=1))
    return pd.concat(out), pk


if __name__ == "__main__":
    print(G.shape[1], "versions; above zero 2022-26:", ((1 + G[G.index >= '2022']).prod() > 1).sum())
    ns = [c for c in G if c.split("|")[3] in ("0", "0.0")]
    for nm, X in (("all versions", G), ("versions without a stop", G[ns]), ("vol only", G[[c for c in G if c[:3] == "vol"]])):
        for n in (1, 10):
            for key in ("sr", "cagr"):
                x, pk = chain(X, n, key)
                line(f"chain {nm} best {n} by {key}", x, "chain", start="2022-01-01")
            print("   ", pk)
    line("average of all", G.mean(axis=1), start="2022-01-01")
    g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731
    for tag, cols in (("stop50", [c for c in Rn if "nostop" not in c]), ("no stop", [c for c in Rn if "nostop" in c])):
        for st in ("2020-07-01", "2022-01-01"):
            r = Rn.loc[Rn.index >= st, cols]
            print("random coins", tag, st[:4], "median sharpe", round(g(r).median(), 2), "best", round(g(r).max(), 2), "median cagr", round(np.median([stat(r[c])["cagr"] for c in r]), 1), "| rule vol180|100|0.4|.5|28:", round(g(G.loc[G.index >= st, "vol180|100|0.4|0.5|28"]), 2))
    for p in (("sig", 0), ("top", 1), ("q", 2), ("stop", 3), ("hold", 4)):
        z = g(G[G.index >= "2022"])
        print(p[0], z.groupby([c.split("|")[p[1]] for c in G]).mean().round(2).to_dict())
