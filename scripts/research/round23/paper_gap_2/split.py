"""Every coin account's result so far split into price, funding and cost, from its own day rows.  split.py <snapshot>"""
import json, glob, os, sys
import pandas as pd
rows = []
for f in sorted(glob.glob(f"{sys.argv[1]}/forward-bot/*.json")):
    j = json.load(open(f)); n = os.path.basename(f)[:-5]; ds = j.get("days")
    if not isinstance(ds, list) or not ds or "price" not in ds[-1] and "funding" not in ds[-1]: continue
    s = lambda k: sum(d.get(k) or 0 for d in ds)
    d = ds[-1]
    rows.append(dict(book=n, days=len(ds), first=pd.Timestamp(ds[0]["t"], unit="s").strftime("%d %H:%M"), last=pd.Timestamp(j["last"] if isinstance(j["last"], float) else d["t"], unit="s").strftime("%d %H:%M"),
                     pnl=j["equity"] - 1e5, price=s("price"), fund=s("funding"), cost=-s("cost"), gross=d.get("gross"), net=d.get("net"), n=(d.get("longs") or 0) + (d.get("shorts") or 0)))
t = pd.DataFrame(rows); t["rest"] = t.pnl - t.price - t.fund - t.cost
t = t.sort_values("pnl"); print(t.round(2).to_csv(sep=" ", index=False, float_format="%.6g"))
print("sum", t[["pnl", "price", "fund", "cost", "rest"]].sum().round(0).to_dict())
