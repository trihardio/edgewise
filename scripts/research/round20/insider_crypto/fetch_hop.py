"""One hop further: did tokens sent out of an insider wallet reach an exchange within 3 days?

Exchange wallets: GraphSense TagPacks on disk (Etherscan names and the exchanges' own reserve lists, published 2021 to 2023).
For each event of at least 0.05% of supply (one a coin in 3 days, coin already has a perp): the receiver is an exchange wallet itself, or the receiver's
next transfers of the same token (first 1,000) go to one. The event is dated by the arrival, so nothing is known early.
"""
import gzip, json, re, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

import fetch_chain as fc

H = Path(__file__).resolve().parent
TP = H.parents[3] / "data/onchain/tagpacks"
LAB = {}
for f in list(TP.glob("exchange-wallets-*.yaml")) + [TP / "etherscan-wordcloud-exchange.yaml"]:
    for a in re.findall(r"0x[0-9a-fA-F]{40}", f.read_text(encoding="utf8")):
        LAB[a.lower()] = f.stem.replace("exchange-wallets-", "")
print("exchange wallets", len(LAB), flush=True)
E = pd.read_parquet(H / "data/chain_events.parquet")
E = E[E.v >= .0005]
E = E[E.groupby("coin").t.diff().fillna(pd.Timedelta("99D")) > pd.Timedelta("3D")]
E = E.sample(frac=1, random_state=7)
OUT = H / "data/hops.jsonl"
done = {tuple(json.loads(x)["k"]) for x in OUT.open()} if OUT.exists() else set()
addr = {b: a for b, p, a in fc.coins()}
print("events", len(E), "direct to an exchange", int(E.to.isin(LAB).sum()), flush=True)
with OUT.open("a") as f:
    for n, (c, ts, v, w, to) in enumerate(E[["coin", "ts", "v", "wallet", "to"]].itertuples(index=False)):
        k = (c, int(ts), to)
        if k in done or c not in addr:
            continue
        hit = None
        if to in LAB:
            hit = [int(ts), LAB[to]]
        else:
            r = fc.call(f"&contractaddress={addr[c]}&address={to}&page=1&offset=200&startblock=0&sort=asc")
            for x in fc.slim(r or []):
                if x[1] == to and ts <= x[0] <= ts + 3 * 86400 and x[2] in LAB:
                    hit = [x[0], LAB[x[2]]]
                    break
            time.sleep(.3)
        f.write(json.dumps(dict(k=k, v=float(v), hit=hit, n=None if to in LAB else len(r or []))) + "\n")
        f.flush()
        if n % 50 == 0:
            print(n, c, hit, flush=True)
print("done", flush=True)
