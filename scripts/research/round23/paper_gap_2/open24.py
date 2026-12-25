"""The seven accounts that opened on 24 December: the live rule asked again for that moment, against what the ledger holds.  open24.py [names]"""
import env, sys, time
import numpy as np, pandas as pd
from lemma.forwardtest import lean_all as la, gate_crowd as gc, coin_ban as cb, big_money_lean as bm, lean_okx as lo, flow_book as fb, ml_crypto as ml, flow_v2 as f2, coin_pick_book as cp
env.patch()
DAY = pd.Timestamp("2026-12-23", tz="UTC")
RULE = {"lean_all": lambda n: la.target(n)[0], "gate_crowd": lambda n: gc.target(n)[0], "big_money_lean": lambda n: bm.target(DAY), "lean_okx": lambda n: lo.target(DAY),
        "big_money_lean_ban": lambda n: cb.ban(bm.target(DAY), set(cb.flags(n, list((w := bm.target(DAY)).index[w > 0]))))}
for name in sys.argv[1:] or RULE:
    L = env.ledger(name); t = L["days"][-1]["t"] if name != "big_money_lean" else L["last"]
    try: w = RULE[name](t)
    except Exception as e: print(name, "failed:", type(e).__name__, str(e)[:200]); continue
    live = pd.Series({s: p["weight"] for s, p in L["positions"].items()}, dtype=float); x = pd.concat([live, w[w.abs() > 1e-9]], axis=1, keys=["live", "again"]).fillna(0)
    d = (x.live - x.again).abs()
    print(name, pd.Timestamp(t, unit="s").strftime("%d %H:%M"), "coins", len(live), (w.abs() > 1e-9).sum(), "likeness %.4f" % x.corr().iloc[0, 1], "difference in all %.2f%% of the account" % (100 * d.sum()), d.nlargest(3).round(4).to_dict(), flush=True)
