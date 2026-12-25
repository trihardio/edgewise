"""The repair, tried here only: an empty adjusted close of a rebuilt day takes that day's close (it is the newest day, so no later dividend changes it)."""
import env, pandas as pd
from lemma.forwardtest import stock_book as sb, us_engine as ue, us_shield as us
env.patch(); S = pd.Timestamp("2026-12-24")
try: print("as it is:", ue.targets(S, False).round(4).to_dict())
except Exception as e: print("as it is:", type(e).__name__, e)
e0 = sb.yahoo(["SPY", "HYG"], S - pd.Timedelta(days=700)); print("SPY, HYG adjusted close on 24 December as the Shield reads them:", [float(e0[s]["adj close"].loc[S]) for s in ("SPY", "HYG")])
old = sb.yahoo
def yahoo(syms, start):
    f = old(syms, start); return {s: d.assign(**{"adj close": d["adj close"].fillna(d["close"])}) for s, d in f.items()}
sb.yahoo = yahoo
for c in ("targets", "fetch"):
    if hasattr(getattr(ue, c), "cache_clear"): getattr(ue, c).cache_clear()
print("repaired, A:", ue.targets(S, False).round(4).to_dict())
