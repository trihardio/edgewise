"""Real trades of the over-$300k markets the lab never paged. Keeps, per Thursday: true last YES price, dollars and trades before it, and the next real NO taker trades."""
import json, glob, sys, time, urllib.request, concurrent.futures as cf, numpy as np, pandas as pd, pathlib
F = pathlib.Path(__file__).resolve().parent.parent / "frontier" / "data"; O = pathlib.Path(__file__).resolve().parent / "data" / "big.jsonl"
def g(u):
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r: return json.loads(r.read())
        except Exception as e:
            if k == 5: raise RuntimeError(f"{u[:120]} {e}")
            time.sleep(2 ** k)
r = pd.concat([pd.read_parquet(F / s) for s in ("pm_no.parquet", "pm_all4_no.parquet")]); b = r[(r["cum"] == 1e6) & (r.name0 == "Yes")]
hot = set(b[b["last"].between(.2, .5) & b.H.between(10, 45)].id); C = {}
for f in glob.glob(str(F / "pm_all*/m_*.jsonl")):
    for l in open(f, encoding="utf-8"):
        if l.strip(): m = json.loads(l); C[m["id"]] = m["conditionId"]
T = b.groupby("id").ts.apply(lambda x: sorted(set(x))).to_dict(); V = b.groupby("id").vol.first()
done = {json.loads(l)["id"] for l in open(O)} if O.exists() else set(); todo = sorted([i for i in T if i not in done and (i in hot or V[i] < 5e6)], key=lambda i: (i not in hot, V[i]))
print(len(T), "big;", len(hot), "in the chosen cells;", len(todo), "to do", flush=True)
def one(i):
    parts, cur, t0, full = [], "", T[i][0], False
    try:
        for pg in range(1500):
            d = g(f"https://data-api.polymarket.com/v2/trades?condition={C[i]}&limit=1000" + (f"&cursor={cur}" if cur else "")); x = d["data"]
            parts.append(np.array([[z["timestamp"], z["price"] if z["outcome_index"] == 0 else 1 - z["price"], (z["side"][0] == "B") == (z["outcome_index"] == 1), z["price"] * z["size"]] for z in x], float).reshape(-1, 4)); cur = d["pagination"].get("next_cursor")
            if not cur or not d["pagination"].get("has_more"): full = True; break
            if x and x[-1]["timestamp"] < t0 - 7 * 86400:
                a = np.concatenate(parts)
                if a[a[:, 0] < t0, 3].sum() > 6e4: break
    except RuntimeError as e: return json.dumps({"id": i, "err": str(e)[:100], "rows": []})
    a = np.concatenate(parts); a = a[np.argsort(a[:, 0], kind="stable")]; out = []
    for t in T[i]:
        n = np.searchsorted(a[:, 0], t, "left"); q = a[n:]; q = q[(q[:, 0] <= t + 3 * 86400) & (q[:, 2] == 1) & (q[:, 3] >= 1)]; c = np.cumsum(q[:, 3]); k = np.searchsorted(c, 50)
        out.append([t, a[n - 1, 1] if n else None, (t - a[n - 1, 0]) / 86400 if n else None, float(a[:n, 3].sum()), int((a[:n, 0] >= t - 7 * 86400).sum()), 1 - q[0, 1] if len(q) else None, q[0, 0] if len(q) else None, float(((1 - q[:k + 1, 1]) * q[:k + 1, 3]).sum() / q[:k + 1, 3].sum()) if len(q) else None])
    return json.dumps({"id": i, "full": full, "n": len(a), "rows": out})
with open(O, "a") as f, cf.ThreadPoolExecutor(8) as ex:
    for k, x in enumerate(cf.as_completed([ex.submit(one, i) for i in todo])):
        f.write(x.result() + "\n")
        if k % 25 == 0: f.flush(); print(k, flush=True)
print("done", flush=True)
