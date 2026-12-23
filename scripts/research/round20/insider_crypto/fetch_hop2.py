"""Was the receiver already a hub on the day? Time of its 50th and 200th transfer of the token. Usage: fetch_hop2.py first | new

first: the busy receivers of the first 55 coins. new: every event of coins that were not in that sample (fresh proof for the rule found there).
"""
import json, sys, time
from pathlib import Path

import pandas as pd

import fetch_chain as fc

H = Path(__file__).resolve().parent
OUT = H / "data/hops2.jsonl"
done = {tuple(json.loads(x)["k"]) for x in OUT.open()} if OUT.exists() else set()
addr = {b: a for b, p, a in fc.coins()}
old = [json.loads(x) for x in (H / "data/hops.jsonl").open()]
if sys.argv[1] == "first":
    J = [(*x["k"], x["v"], "first") for x in old if (x["n"] or 0) >= 200]
else:
    E = pd.read_parquet(H / "data/chain_events.parquet")
    E = E[(E.v >= .0005) & ~E.coin.isin({x["k"][0] for x in old})]
    E = E[E.groupby("coin").t.diff().fillna(pd.Timedelta("99D")) > pd.Timedelta("3D")].sample(frac=1, random_state=8)
    J = [(c, int(t), to, float(v), "new") for c, t, to, v in E[["coin", "ts", "to", "v"]].itertuples(index=False)]
print(len(J), "events", flush=True)
seen = {}
with OUT.open("a") as f:
    for n, (c, ts, to, v, s) in enumerate(J):
        if (c, ts, to) in done:
            continue
        if (c, to) not in seen:
            r = fc.slim(fc.call(f"&contractaddress={addr[c]}&address={to}&page=1&offset=200") or [])
            seen[c, to] = (r[49][0] if len(r) >= 50 else None, r[199][0] if len(r) >= 200 else None, len({x[1] for x in r} | {x[2] for x in r}))
            time.sleep(.3)
        a, b, k = seen[c, to]
        f.write(json.dumps(dict(k=(c, ts, to), v=v, t50=a, t200=b, partners=k, set=s)) + "\n")
        f.flush()
        if n % 50 == 0:
            print(n, c, flush=True)
print("done", flush=True)
