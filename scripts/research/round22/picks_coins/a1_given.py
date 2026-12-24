"""The coin picks as they were given and really traded on paper: data/portfolio/paper.json (read only). R is the broker's own, after fees and funding."""
import json

import numpy as np
import pandas as pd

d = json.load(open("data/portfolio/paper.json", encoding="utf-8"))
rows = []
for t in d["trades"]:
    if t["market"] != "crypto":
        continue
    s = t.get("setup") or {}
    fl = s.get("flags") or {}
    rows.append(dict(id=t["id"], sym=t["symbol"], side=t["side"], opened=pd.Timestamp(t["opened"], unit="s"), closed=pd.Timestamp(t["closed"], unit="s"), r=t["r"], reason=t["reason"],
                     entry=t["entry"], stop=t["stop"], target=t["target"], kind=s.get("kind"), strat=s.get("strategy"), spec=str(s.get("spec"))[:40], grade=s.get("grade"), risk=s.get("risk"),
                     fired=s.get("fired"), rr=s.get("rr"), checks=sum(map(bool, fl.values())) if fl else np.nan, how=s.get("how"), type=t["type"]))
x = pd.DataFrame(rows)
x["day"] = x.opened.dt.floor("D")
x["limit"] = x.spec.str.startswith("limit:")
x.to_parquet("scripts/research/round22/picks_coins/data/given.parquet")
print(len(x), "crypto trades", x.opened.min(), x.opened.max(), "days", x.day.nunique())


def tab(by):
    g = x.groupby(by, dropna=False)
    o = g.agg(n=("r", "size"), days=("day", "nunique"), win=("r", lambda v: 100 * (v > 0).mean()), avg_r=("r", "mean"), sum_r=("r", "sum"), med=("r", "median"))
    dd = x.groupby([*(by if isinstance(by, list) else [by]), "day"], dropna=False).r.mean().groupby(level=list(range(len(by) if isinstance(by, list) else 1)), dropna=False).agg(["mean", "std", "size"])
    o["t_days"] = dd["mean"] / dd["std"] * dd["size"] ** .5
    print(o.round(2).to_string(), "\n")


tab(["limit", "side"])
tab(["strat"])
tab(["grade"])
tab(["risk"])
tab(["checks"])
tab(["reason"])
