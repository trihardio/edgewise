"""Yearly choice among the gated versions, against random coins under the same gate, bitcoin and the coin market; alpha of the chain."""
from chain import chain
from lib import *

G = pd.concat([pd.read_parquet(HERE / f"data/gated_{s}.parquet") for s in ("vol30", "vol90", "vol180")], axis=1)
Rn = pd.read_parquet(HERE / "data/gated_random.parquet")
G, Rn = G[G.index >= "2020-07-01"], Rn[Rn.index >= "2020-07-01"]
g = lambda z: z.mean() / z.std() * 365**.5  # noqa: E731
P = perps()
U = P.uni(100)
M = np.vstack([U[:1] * 0., norm(U.astype(float))[:-1]])
mk = pd.DataFrame({"btc": P.ret[:, P.btc], "alt": np.nansum(M * np.nan_to_num(P.ret), 1)}, P.idx)
hold = {}
for n in (1, 5, 10):
    for key in ("sr", "cagr"):
        x, pk = chain(G, n, key)
        line(f"gated chain best {n} by {key}", x, "chain2", start="2022-01-01")
        hold[n, key] = x
    print("   ", pk)
bull = G[[c for c in G if c.endswith("bull")]]
x, pk = chain(bull, 1); line("chain inside bull only", x, "chain2", start="2022-01-01")
z = pd.concat([g(G[G.index >= "2022"]).rename("s")], axis=1); z["gate"] = [c.split("|")[4] for c in z.index]; z["stop"] = [c.split("|")[3] for c in z.index]
print(z.groupby(["gate", "stop"]).s.mean().unstack().round(2).to_string())
for st in ("0", "0.5"):
    r = Rn[[c for c in Rn if c.split("|")[1] == st]]
    for a in ("2020-07-01", "2022-01-01"):
        r_ = r[r.index >= a]
        print("random coins in bull, stop", st, a[:4], "median", round(g(r_).median(), 2), "best of 16", round(g(r_).max(), 2), "| vol180|100|0.2:", round(g(G.loc[G.index >= a, f"vol180|100|0.2|{st}|bull"]), 2))
for nm, x in (("chain best 1 sr", hold[1, "sr"]), ("vol180 bull stop0.5", G["vol180|100|0.2|0.5|bull"])):
    A = np.column_stack([np.ones(len(x)), mk.loc[x.index]])
    b, *_ = np.linalg.lstsq(A, x, rcond=None); e = x - A @ b
    se = np.sqrt((e @ e / (len(x) - 3)) * np.linalg.inv(A.T @ A)[0, 0])
    print(nm, "alpha a year", round(b[0] * 36500, 1), "t", round(b[0] / se, 2), "beta btc, alts", b[1:].round(2))
