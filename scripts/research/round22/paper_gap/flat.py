"""The accounts that have not traded: what they know, what they wait for, what they say they missed."""
import env, json, time
def short(v, n=260):
    s = json.dumps(v, default=str); return s if len(s) <= n else s[:n] + f"...({len(v) if hasattr(v, '__len__') else ''})"
skip = {"balance", "equity", "peak", "history", "curve", "days", "coins", "positions", "trades", "funding", "cost", "since", "next_try"}
for n in ("cascade_rebound", "crash_net", "vol_regime", "as_one_seller", "calm_bulls", "kickoff_short", "reopen_fade", "prize_fade", "auction_clock", "crowd_clock", "lockup_fade", "insider_score",
          "filing_drift_fast", "filing_drift_fast_hedged", "weekend_snapback", "coin_rotation"):
    try: L = env.ledger(n)
    except Exception as e: print("==", n, type(e).__name__, e); continue
    print("==", n, "since", time.strftime("%d %H:%M", time.gmtime(L["since"])) if L.get("since") else None, "days", [d[0] if isinstance(d, list) else d for d in (L.get("days") or [])][-3:], "trades", len(L.get("trades") or []), "pos", len(L.get("positions") or {}))
    for k, v in L.items():
        if k not in skip and v not in (None, [], {}, 0, 0.0, False): print("  ", k, short(v))
