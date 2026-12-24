"""The older bots' ledger: what was opened since 20 December, and all closed trades by how they were chosen."""
import env, json, collections
import pandas as pd
L = json.load(open(env.SNAP / "paper.json"))
f = lambda t: pd.Timestamp(t, unit="s").strftime("%m-%d %H:%M") if t else None
rows = []
for x in L["trades"] + L["positions"]:
    s = x["setup"] or {}
    net = x.get("pnl", x.get("net")); 
    rows.append(dict(mkt=x["market"], sym=x["symbol"].split(":")[1], side=x["side"], typ=x["type"], how=s.get("how"), fired=s.get("fired"), strat=(s.get("strategy") or "")[:28], opened=x["opened"], closed=x.get("closed"), entry=x["entry"], exit=x.get("exit"), why=x.get("reason") or x.get("why"), risk=x["risk"], pnl=net, r=x.get("r")))
d = pd.DataFrame(rows)
print(sorted(set().union(*[t.keys() for t in L["trades"][-5:]])))
d.to_parquet(env.HERE / "data/old_trades.parquet")
r = d[d.opened >= pd.Timestamp("2026-12-21").timestamp()].copy(); r["opened"] = r.opened.map(f); r["closed"] = r.closed.map(lambda t: f(t) if t == t else None)
print(r.drop(columns=["how"]).to_string(index=False)[:3000])
