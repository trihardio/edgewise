"""The lab's own simulator and its own rolling choice, with only the '#' fix added to its event list."""
import sys
sys.path.insert(1, __import__("os").path.abspath(__file__ + "/../../insider_crypto"))
from r6_team import *
import ev, evbook

o, f, v = (x[x.index >= "2022-10-01"] for x in ev.panel())
S = evbook.Sim(o, f, v, 2e6)
for n in ("lab_events", "lab_events_hash_fixed"):
    e = pd.read_parquet(H / f"data/{n}.parquet")
    e = e[e.coin.isin(o.columns) & ~e.coin.isin(("BTC", "ETH", "SOL")) & (e.t < o.index[-2])].assign(side=-1).reset_index(drop=True)
    V = {}
    for g, z, h, hd, s in itertools.product(("team", "rest", "all"), (0, 1e6), (18, 42, 84), ("btceth", "alts", "twins"), (-1, 1)):
        x = e if g == "all" else e[e.team == (g == "team")]
        V[f"{g}|{z}|{h}|{hd}|{s}"] = S.run(x[x.usd >= z].assign(side=s), h, hedge=hd)
    V = pd.DataFrame(V)[lambda x: x.index >= "2022-12-01"]
    out = []
    for a in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        p = V[V.index < a]
        out.append(V.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=6)), (p.mean() / p.std()).nlargest(5).index].mean(axis=1))
    print(n, stat(pd.concat(out)))
