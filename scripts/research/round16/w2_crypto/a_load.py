"""Part A: read-only load of the paper ledger's crypto trades and unfilled orders into a flat table (out/paper_*.csv)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
P = json.loads((ROOT / "data" / "portfolio" / "paper.json").read_text(encoding="utf-8"))


def flat(x: dict) -> dict:
    s = x.get("setup") or {}
    pl = s.get("plan") or {}
    return dict(
        id=x.get("id"), sym=x["symbol"], side=x["side"], type=x.get("type"), r=x.get("r"), pnl=x.get("pnl"),
        entry=x.get("entry"), stop=x.get("stop"), target=x.get("target"), exit=x.get("exit"), reason=x.get("reason"),
        opened=x.get("opened"), closed=x.get("closed"), risk=x.get("risk"),
        strat=s.get("strategy"), spec=s.get("spec"), kind=s.get("kind"), level=s.get("level"), tf=s.get("tf"),
        grade=s.get("grade"), sgrade=s.get("strategy_grade"), riskword=s.get("risk"), rr=s.get("rr"), fired=s.get("fired"),
        met=s.get("met"), total=s.get("total"), how=s.get("how"), seen=s.get("seen"), order=s.get("order"),
        missing=json.dumps(s.get("missing")) if s.get("missing") is not None else None,
        near_miss=json.dumps(s.get("near_miss")) if s.get("near_miss") is not None else None,
        conditions=json.dumps(s.get("conditions")) if s.get("conditions") is not None else None,
        size_pct=s.get("size_pct"), cost_r=s.get("cost_r"), watch=s.get("watch_only"), size_test=s.get("size_test"),
        plan_entry=pl.get("entry"), plan_stop=pl.get("stop"), expires=s.get("expires"),
        flags=",".join(k for k, v in (s.get("flags") or {}).items() if v),
        why=" | ".join(s.get("why") or [])[:400], conf=s.get("confidence"), bot=s.get("bot"),
    )


tr = pd.DataFrame([flat(x) for x in P["trades"] if x.get("market") == "crypto"])
un = pd.DataFrame([flat(x) for x in P["unfilled"] if x.get("market", "crypto") == "crypto"])
for d in (tr, un):
    for c in ("opened", "closed", "seen", "expires"):
        if c in d:
            d[c] = pd.to_datetime(d[c], unit="s", utc=True)
tr.to_csv(HERE / "out" / "paper_trades.csv", index=False)
un.to_csv(HERE / "out" / "paper_unfilled.csv", index=False)
print("trades", len(tr), "unfilled", len(un), tr["opened"].min(), tr["opened"].max())
print(tr.groupby(["strat"], dropna=False)["r"].agg(["count", "sum", "mean"]).round(2).to_string())
print(tr.groupby(["kind", "side", "type"], dropna=False)["r"].agg(["count", "sum", "mean"]).round(2).to_string())
print(tr["reason"].value_counts().head(8).to_string())
print("fired", tr["fired"].value_counts(dropna=False).to_dict(), "missing set", tr["missing"].notna().sum(),
      "near_miss set", tr["near_miss"].notna().sum())
print("unfilled keys", sorted(P["unfilled"][0].keys()) if P["unfilled"] else None)
