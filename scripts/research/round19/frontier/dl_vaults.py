"""Track record of every public vault, dead ones included. Filter is on size only: at least $1,000 made OR lost at any stored point, any window."""
import json, hl
v = json.load(open(hl.D / "hl_vaults.json"))
pick = []
for x in v:
    m = max(abs(float(p)) for w, ps in x["pnls"] if w == "allTime" for p in ps) if x["pnls"] else 0
    if m >= 1000: pick.append((x["summary"]["createTimeMillis"], x["summary"]["vaultAddress"], x["summary"]["isClosed"]))
pick.sort(); print(len(v), "vaults,", len(pick), "kept", flush=True)
out = hl.D / "vault_hist.jsonl"
done = {json.loads(l)["a"] for l in open(out)} if out.exists() else set()
with open(out, "a") as f:
    for i, (t, a, c) in enumerate(pick):
        if a in done: continue
        try: d = hl.post({"type": "vaultDetails", "vaultAddress": a})
        except RuntimeError as e: print(e, flush=True); continue
        if not d: continue
        p = dict(d["portfolio"])
        f.write(json.dumps({"a": a, "name": d["name"], "leader": d["leader"], "t0": t, "closed": c, "com": d["leaderCommission"], "lf": d["leaderFraction"],
            "nf": len(d["followers"]), "allow": d["allowDeposits"], "rel": d["relationship"]["type"],
            "all": p["allTime"], "month": p["month"]}) + "\n"); f.flush()
        if i % 200 == 0: print(i, flush=True)
print("done", flush=True)
