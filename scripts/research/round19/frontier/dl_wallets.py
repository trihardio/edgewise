"""Equity and profit history of Hyperliquid wallets. The public board lists 48,000 accounts, losers and emptied ones included (56% have lost money).
Sample: a hash of the address, among accounts with $10M+ traded in their life (the board also lists rich accounts with less volume: left out, they are there for being rich). Not chosen on profit. Never chosen on today's balance."""
import json, hashlib, hl
rows = json.load(open(hl.D / "hl_leader.json"))["leaderboardRows"]; w = []
for r in rows:
    p = dict(r["windowPerformances"])["allTime"]
    if float(p["vlm"]) >= 1e7: w.append((hashlib.md5(r["ethAddress"].lower().encode()).hexdigest(), r["ethAddress"], float(p["vlm"]), float(p["pnl"])))
w.sort(); print(len(rows), "listed", len(w), "with $10M traded", flush=True)
out = hl.D / "wallet_hist.jsonl"; done = {json.loads(l)["a"] for l in open(out)} if out.exists() else set()
with open(out, "a") as f:
    for i, (_, a, v, q) in enumerate(w[:1500]):
        if a in done: continue
        try: d = dict(hl.post({"type": "portfolio", "user": a}))
        except RuntimeError as e: print(e, flush=True); continue
        f.write(json.dumps({"a": a, "vlm": v, "pnl": q, "all": d.get("perpAllTime") or d["allTime"], "tot": d["allTime"]}) + "\n"); f.flush()
        if i % 200 == 0: print(i, flush=True)
print("done", flush=True)
