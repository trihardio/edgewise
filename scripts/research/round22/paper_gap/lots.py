"""Event books: what each open lot should be worth now, rebuilt from minute bars and Binance funding."""
import env, sys, json
import numpy as np, pandas as pd
from sim import px, fund, F
f = lambda t: pd.Timestamp(t, unit="s").strftime("%d %H:%M") if isinstance(t, (int, float)) and t > 1e9 else t
L = env.ledger("upgrade_fade")
for l in L["lots"]: print({k: f(v) for k, v in l.items() if len(str(v)) < 90})
print("events", L["events"], "last_event", L["last_event"]); print("done", str(L["done"])[:700])
L = env.ledger("team_fund_exit")
for k in ("open", "signals", "busy", "days"): print(k, str(L[k])[:700])
