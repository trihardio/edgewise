"""The three do-not-hold accounts opened on 24 December: the list applied to my rebuilt weights against what they hold; the loan rates read again."""
import env, json, numpy as np, pandas as pd
from lemma.forwardtest import coin_ban as cb, big_money_lean as bm
got = json.loads((env.CACHE / "coin_ban/2026-12-24.json").read_text()); print("rule", got["rule"], "coins read", len(got["borrow"]), "schedules", len(got["unlock"]))
for name, w in ((cb.LEAN, "big_money_lean"), (cb.FLOW, "flow_v2"), (cb.PICKER, "ml_picker")):
    W = pd.read_parquet(env.HERE / f"data/w_{w}.parquet").fillna(0.); t = W[[c for c in W.columns if str(c) == "24"][0]]; L = env.ledger(cb.FILES[name].removesuffix(".json")); bad = got["removed"][name]
    mine = cb.ban(t, set(bad)); held = pd.Series({s: p["weight"] for s, p in L["positions"].items()}); x = pd.concat([mine, held], axis=1, keys=[0, 1]).fillna(0.)
    print(name, "left out", {k: v[:45] for k, v in list(bad.items())[:12]}, "| weight taken out", round(float(t[t.index.isin(bad)].clip(lower=0).sum()), 3), "| correlation", round(float(x.corr().iloc[0, 1]), 4), "sum of gaps", round(float((x[0] - x[1]).abs().sum()), 3), "banned but held long", [s for s in bad if held.get(s, 0) > 0])
    said = {s: cb.why(got["borrow"].get(cb.bare(s), []), got["unlock"].get(cb.bare(s)), got["rule"]) for s in t.index[t > 0]}; print("   same list from the stored facts:", {k for k, v in said.items() if v} == set(bad))
day = pd.Timestamp("2026-12-24", tz="UTC"); top = sorted(got["borrow"], key=lambda c: -max(got["borrow"][c] or [0]))[:4]
for c in top: print("OKX", c, "stored", got["borrow"][c], "read again", [round(v, 5) for v in cb.loan(c, day)])
