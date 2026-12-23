"""Insider wallets on Ethereum: what the coin does after its first big holders send tokens out.

Insider wallet: among the 6 that received most in the token's first 1,000 transfers, at least 0.3% of the supply. Known long before any trade here.
Skipped at a moment t if the wallet made over 200 sends in the 90 days before (exchange, airdrop or staking contract).
Event: sends of one wallet within a UTC hour bucket, added up, at least x of the minted supply, receiver not another insider of the coin.
"""
import gzip
import itertools
import json

import numpy as np
import pandas as pd

from ev import D, fwd, market, panel, tstat
from evbook import MAJ, Sim
from stats import log, st, yr

rows = []
nc = 0
for p in sorted((D / "chain").glob("*.json.gz")):
    z = json.loads(gzip.decompress(p.read_bytes()))
    if not z["wallets"] or not z["minted"]:
        continue
    nc += 1
    ins = set(z["wallets"])
    for w, L in z["wallets"].items():
        out = [(t, d, v / z["minted"]) for t, s, d, v in L if s == w and d not in ins and d != "0x" + "0" * 40 and v > 0]
        if not out:
            continue
        x = pd.DataFrame(out, columns=["t", "to", "v"]).sort_values("t")
        x["n90"] = [k - j for k, j in enumerate(np.searchsorted(x.t.to_numpy(), x.t.to_numpy() - 90 * 86400))]
        x = x[x.n90 <= 200]
        g = x.groupby(x.t // 3600).agg(t=("t", "max"), v=("v", "sum"), to=("to", "first"))
        for t, v, to in g.itertuples(index=False):
            rows.append((z["coin"], t, v, w, to))
E = pd.DataFrame(rows, columns=["coin", "ts", "v", "wallet", "to"])
E["t"] = pd.to_datetime(E.ts, unit="s").astype("datetime64[ns]")
E = E[(E.v < .5)].sort_values("t")
o, f, q = panel()
k = o.index >= "2021-01-01"
o, f, q = o[k], f[f.index >= "2021-01-01"], q[k]
r, liq, m = market(o, f, q, 1e6)
E = E[E.coin.isin(o.columns) & (E.t >= o.index[0]) & (E.t < o.index[-1])]
E["side"] = -1
E.to_parquet(D / "chain_events.parquet")
print("coins read", nc, "events", len(E), "coins with events", E.coin.nunique(), E.groupby(E.t.dt.year).size().to_dict())
for lo, hi in ((1e-6, .0005), (.0005, .002), (.002, .01), (.01, .5)):
    e = E[(E.v >= lo) & (E.v < hi)]
    # one event a coin a week
    e = e[e.groupby("coin").t.diff().fillna(pd.Timedelta("99D")) > pd.Timedelta("3D")]
    X = fwd(e, r, m, (6, 18, 42, 84, 180))
    c = [tstat(X[f"x{b}"], X.t.dt.normalize()) for b in (6, 18, 42, 84, 180)]
    print(f"sent {lo * 100:.4f}-{hi * 100:.2f}% of supply: 1d 3d 7d 14d 30d ", "  ".join(f"{a:+.2f}({t:+.1f})" for a, t, _, _ in c), f"n={c[2][2]} coins={X.coin.nunique()}")
S = Sim(o, f, q, 1e6)
V = {}
for x, h, hd in itertools.product((.0002, .001, .003, .01), (18, 42, 84, 180), ("btceth", "alts")):
    V[f"chain|{x}|{h}|{hd}"] = S.run(E[E.v >= x], h, hedge=hd)
V = pd.DataFrame(V)
T = pd.DataFrame({c: st(V[c]) for c in V}).T
log(f"chain_{nc}coins", [dict(name=c, **T.loc[c]) for c in T.index])
print("versions", len(T), "median Sharpe", T.sh.median())
for c in T.sh.sort_values(ascending=False).index[:4]:
    print(c, T.loc[c].to_dict(), yr(V[c]))
