"""The last checks: accounts that have not traded (should they have?), the coin that left Flow Book for a day, the fund swap that came a day late."""
import env, json, pickle, time
import numpy as np, pandas as pd
import sim
G = lambda t: time.strftime("%d %H:%M", time.gmtime(t))
# 1. Prize Fade: every notice read since the account began
L = env.ledger("prize_fade"); print("prize_fade since", G(L["since"]), "events", len(L.get("events") or []), "missed", L.get("missed"))
for k, h in sorted(L["done"].items(), key=lambda x: x[1]):
    if h >= L["since"] // 3600 - 7: print("  ", G(h * 3600), k[:40])
for e in (L.get("events") or [])[-10:]: print("  event", {k: e[k] for k in e if k in ("coin", "kind", "event", "result", "title")})
# 2. Crash Net: the deepest fall inside one 15-minute bar against the nearest order (5 v under the open of the bar before)
L = env.ledger("crash_net"); v = L["list"]["v"]; worst = []
for s in v:
    d = pd.concat([pd.read_parquet(p, columns=["t", "open", "low"]) for p in sorted((env.HERE / "data/min").glob(f"2[23]_{s}.parquet"))]); d["b"] = d.t // 900000
    g = d.groupby("b").agg(o=("open", "first"), l=("low", "min")); x = (g.l / g.o.shift(1) - 1)[g.index >= L["since"] // 900 + 1]
    worst.append((round(float(x.min() / v[s]), 2), s, round(100 * float(x.min()), 2)))
print("crash_net: coins", len(v), "deepest falls in units of v (an order fills at -5)", sorted(worst)[:4], "missed bars", len(L["missed"]), "seen", L["seen"] - int(L["since"] // 900), "bars since start")
# 3. Cascade Rebound: worst 4 hours of the average coin since 22 December
H = sim.M[sim.M.index % 3600000 == 0]; r4 = (H / H.shift(4) - 1).mean(axis=1); print("cascade: worst 4 hours of the average coin", round(100 * float(r4.min()), 2), "% (needs -9)")
# 4. Flow Book: which held coins were bought (again) on 23 or 24 December although the rule wanted them the day before
P = env.ledger("flow_book")["positions"]; W = pd.read_parquet(env.HERE / "data/w_flow_book.parquet"); print("weights", W.shape, "index", list(W.index)[:4], "cols", list(W.columns)[:4]); k = next(iter(P)); print(k, P[k])
W = W if set(map(str, W.columns)) & set(P) else W.T
rows = [pd.Series(W.iloc[i], dtype=float).fillna(0) for i in range(min(3, len(W)))]
D = env.ledger("flow_book")["days"]; at = [D[i]["t"] for i in range(len(D))] if isinstance(D[0], dict) else []; print("day stamps", [G(t) for t in at])
print("sizes a day", [round(float(w.abs().sum()), 3) for w in rows], "coins", [int((w != 0).sum()) for w in rows])
print("turnover between the rebuilt days", [round(float((rows[i] - rows[i - 1]).abs().sum()), 3) for i in range(1, len(rows))])
# 5. Discount Snapback: names it held against names it should have held, 22 to 23 December closes
Q = pickle.load(open(env.HERE / "data/funds.pkl", "rb"))["prices"]
def tr(s, a, b): f = Q[s]; return float(f.loc[b, "adj close"] / f.loc[a, "adj close"] - 1) if b in f.index and a in f.index else np.nan
for s in ("AVK", "TYG", "RVT"): print(s, "22 to 23 Dec", round(100 * tr(s, "2026-12-22", "2026-12-23"), 2), "%", "last rows", Q[s]["close"].tail(3).round(2).to_dict())
