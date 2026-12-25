"""The single-coin shorts of the ledgers (venue_fade, upgrade_fade, listing_short, bounce_short, team_fund_exit): price, funding and fees rebuilt from Binance."""
import env, json, sys, time
import numpy as np, pandas as pd
B = "https://fapi.binance.com/fapi/v1"
NOW = int(sys.argv[1]) if len(sys.argv) > 1 else int(time.time() // 60 * 60000)
for name in ("venue_fade", "upgrade_fade", "listing_short"):
    L = env.ledger(name)
    for x in L.get("shorts") or L.get("lots") or []:
        if not x.get("sym") and not x.get("coin"): print(name, json.dumps(x)[:300]); continue
        sym = x.get("sym") or x["coin"] + "USDT"; t0 = x.get("opened") or x.get("t")
        if not t0: print(name, json.dumps(x)[:400]); continue
        f = env.get(f"{B}/fundingRate", symbol=sym, startTime=int(t0 * 1000), endTime=NOW, limit=1000)
        q = x.get("size", 0) / x["entry"] if x.get("entry") else np.nan
        until = L.get("paid") or x.get("paid") or L["last"] * 1000
        got = [(r["fundingTime"], float(r["fundingRate"]), float(r["markPrice"])) for r in f]
        m = env.get(f"{B}/klines", symbol=sym, interval="1m", startTime=int(t0 // 60 * 60000), endTime=int(t0 // 60 * 60000) + 59999)
        print(name, sym, "opened", pd.Timestamp(t0, unit="s").strftime("%d %H:%M"), "entry", x.get("entry"), "minute bar", m[0][1:5] if m else None,
              "| funding ledger", round(x.get("funding", 0), 1), "rebuilt", round(sum(q * r * p for t, r, p in got if t <= until + 60000), 1), f"n={len(got)}",
              "sum of rates %.2f%%" % (100 * sum(r for _, r, _ in got)), "price now", x.get("price"), "keys", list(x)[:0])
        print("   rates %:", " ".join(f"{100*r:.2f}" for _, r, _ in got))
