"""Stock accounts: their own rule on the data as it is now, for the evenings since they began, against the orders in the ledgers."""
import env, json, time
import pandas as pd
from lemma.forwardtest import idx_panel, idx_neural as nn, idx_leaders as il, idx_trend_state as ts, idx_vote as iv, us_engine as ue, crowd_clock as cc, lockup_fade as lf, auction_clock as ac
env.patch(); iv.STATE = env.CACHE / "idx_vote/state.json"; ue.CACHE = env.CACHE / "history.parquet"; ac.CACHE = env.CACHE / "schedule.json"
def short(o): return [(x["sym"], round(x.get("buy", x.get("to", x.get("sell", 0))) or 0, 3)) for x in o]
def led(n, idx=True):
    L = env.ledger(n, idx); return L, short(L["orders"])
p = idx_panel.load(pd.Timestamp("2026-12-23")); c = p["close"].ffill(); ma = c.rolling(50, min_periods=40).mean(); b = (c > ma).where(c.notna() & ma.notna()).mean(axis=1)
days = p["index"].index; print("IDX sessions", [str(d.date()) for d in days[-4:]], "share of stocks over their 50-day average", b.tail(6).round(3).tolist())
print("neural: sessions since the last look", (len(days) - 1 - days.get_loc(nn.ANCHOR)) % nn.EVERY, "of", nn.EVERY)
def tryit(name, f, want):
    try: got = short(f())
    except Exception as e: got = f"{type(e).__name__}: {str(e)[:150]}"
    print(name, "| ledger", want[:12], "| now", got[:14] if isinstance(got, list) else got, "| SAME" if got == want else "| DIFFERENT", flush=True)
E = lambda: {"positions": {}, "orders": [], "equity": 1e8, "cash": 1e8, "trades": [], "peak": 1e8, "last": None, "checked": None, "since": None, "days": []}
for d in ("2026-12-22", "2026-12-23"):
    d = pd.Timestamp(d); print("== evening of", d.date())
    for name, m in (("idx_leaders", il.LEADERS if hasattr(il, "LEADERS") else None), ("idx_leaders_five", il.FIVE if hasattr(il, "FIVE") else None), ("idx_trend_state", ts.TREND), ("idx_rescue", ts.RESCUE), ("idx_neural_rank", nn.RANK), ("idx_neural_three", nn.THREE)):
        if m is None: m = next((v for v in vars(il).values() if getattr(v, "file", None) == name + ".json"), None) or next(v for t in vars(il).values() if isinstance(t, (list, tuple)) for v in t if getattr(v, "file", None) == name + ".json")
        L, o = led(name); tryit(name, lambda: m.decide(d, json.loads(json.dumps(L)) | {"orders": []}), o)
L, o = led("idx_vote"); tryit("idx_vote (state of 23 Dec kept)", lambda: iv.decide(pd.Timestamp("2026-12-23"), L | {"orders": []}), o)
(env.CACHE / "idx_vote/state.json").unlink(missing_ok=True); tryit("idx_vote (played again from its seed)", lambda: iv.decide(pd.Timestamp("2026-12-23"), L | {"orders": []}), o)
d = pd.Timestamp("2026-12-23")
for name, m in (("us_engine_a", ue.A), ("us_engine_b", ue.B), ("crowd_clock", cc.BOOK), ("lockup_fade", lf.CLOCK)):
    L, o = led(name, False); tryit(name, lambda: m.decide(d, L | {"orders": []}), o)
L, o = led("auction_clock", False); print("auction_clock ledger", L["plan"], "| now", ac.decide(d, L["made"]))
