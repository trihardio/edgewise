"""Coin Pick Book's first slice (24 December 18:01 UTC): the live plan asked again, against the trades in its ledger."""
import env, json, pandas as pd
from lemma.forwardtest import coin_pick_book as cp, coin_ban as cb
env.patch()
L = json.load(open(env.HERE / "data/snap_0723/forward-bot/coin_pick_book.json")); t = L["trades"][0]["t"]
try: P = cp.plan(t)
except Exception as e: raise SystemExit(f"failed: {type(e).__name__} {str(e)[:300]}")
a = pd.Series({(x["sym"], x["qty"] > 0): abs(x["qty"]) * x["entry"] * 7 / 1e5 for x in L["trades"]}); b = pd.Series({(x["sym"], x["side"] == "long"): x["share"] for x in P["picks"]})
y = pd.concat([a, b], axis=1, keys=["live", "again"]).fillna(0); print("trades", len(a), len(b), "likeness %.4f" % y.corr().iloc[0, 1], "gaps %.4f" % (y.live - y.again).abs().sum(), (y.live - y.again).abs().nlargest(4).round(4).to_dict())
st = pd.DataFrame([(x["sym"], abs(x["stop"] / x["entry"] - 1), abs(x["target"] / x["entry"] - 1), x["qty"] > 0) for x in L["trades"]], columns=["s", "stop", "target", "long"]).set_index(["s", "long"]); q = pd.DataFrame([(x["sym"], x["stop"], x["target"], x["side"] == "long") for x in P["picks"]], columns=["s", "stop", "target", "long"]).set_index(["s", "long"])
j = st.join(q, rsuffix="_again").dropna(); print("stops alike", j.stop.corr(j.stop_again).round(4), "targets", j.target.corr(j.target_again).round(4))
