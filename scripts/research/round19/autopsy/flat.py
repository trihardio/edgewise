"""Flatten the paper ledger (snapshot copy) into data/trades.csv and data/unfilled.csv."""
import json
from pathlib import Path
import pandas as pd
H = Path(__file__).parent
d = json.loads((H / "data/paper_snapshot.json").read_text())

def row(t):
    s = t.get("setup") or {}; b = s.get("bot") or {}; f = s.get("flags") or {}; i = t.get("init") or {}
    ent = t.get("entry") or t.get("price")
    stop0 = i.get("stop", t.get("stop"))
    return dict(id=t["id"], sym=t["symbol"], mkt=t["market"], side=t["side"], type=t["type"], qty=t["qty"], entry=ent,
        opened=t.get("opened"), created=t.get("created") or i.get("placed"), closed=t.get("closed"), exit=t.get("exit"),
        stop0=stop0, stop1=t.get("stop"), target=i.get("target", t.get("target")), risk=t.get("risk"), pnl=t.get("pnl"), reason=t.get("reason") or t.get("why"),
        r=t.get("r"), high=t.get("high"), low=t.get("low"), fee=(t.get("entry_fee") or 0) + (t.get("exit_fee") or 0), funding=t.get("funding"),
        kind=s.get("kind"), strategy=s.get("strategy"), spec=s.get("spec"), tf=s.get("tf"), sgrade=s.get("strategy_grade"), grade=s.get("grade"),
        met=s.get("met"), rr=s.get("rr"), how=s.get("how"), fired=s.get("fired"), order=s.get("order"), level=s.get("level"), size_pct=s.get("size_pct"), cost_r=s.get("cost_r"),
        conf=b.get("confidence"), confl=b.get("confluence"), bsize=b.get("size"), risk_pct=b.get("risk_pct"), btc=(b.get("market") or {}).get("btc"), alts=(b.get("market") or {}).get("alts"),
        botrun=b.get("run"), nparts=len(t.get("parts") or []), expires=s.get("expires"), **{"f_" + k: v for k, v in f.items()})

for k in ("trades", "unfilled", "positions"):
    x = pd.DataFrame([row(t) for t in d[k]]); x.to_csv(H / f"data/{k}.csv", index=False)
    print(k, x.shape)
