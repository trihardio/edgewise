"""Every account's own tested figures and stop rule, from its module's status() (reads files only)."""
import env, json, importlib
import pandas as pd
from lemma.forwardtest import round19, round20, round21, round22
rows, seen = [], set()
for r in (round19, round20, round21, round22):
    for m in ("crypto", "idx"):
        for s in r.status(m):
            if s["rule"] in seen: continue
            seen.add(s["rule"]); t = s.get("tested") or {}
            rows.append(dict(rule=s["rule"], round=r.__name__[-2:], tier=s.get("tier"), venue=s.get("venue") or m, eq=s.get("equity"), eq0=s.get("equity0") or 1e5, state=s.get("state"), since=s.get("since"), halt=s.get("halt_pct"),
                             sharpe=t.get("sharpe"), year=t.get("year_pct"), dd=t.get("max_drawdown_pct"), window=t.get("window"), note=t.get("note")))
d = pd.DataFrame(rows); d.to_json(env.HERE / "data" / "tested.json", orient="records", indent=0)
print(len(d)); print(d[["rule", "tier", "venue", "eq", "state", "halt", "sharpe", "year", "dd"]].to_csv(sep=" ", index=False))
