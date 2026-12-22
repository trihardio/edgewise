"""Every trade the API still holds (last 10,000 an account) for vaults that ever ran $20,000+. Stored as the position after the last trade of each hour, plus fees and traded value."""
import json, sys, time, hl, pandas as pd, pathlib
O = hl.D / (sys.argv[2] if len(sys.argv) > 2 else "fills"); O.mkdir(exist_ok=True); src = json.load(open(sys.argv[1])); now = int(time.time() * 1000)
for n, (a, t0) in enumerate(src):
    f = O / f"{a}.json"
    if f.exists(): continue
    out, t, k, first, hft = {}, int(t0), 0, None, False
    try:
        for _ in range(6):
            q = hl.post({"type": "userFillsByTime", "user": a, "startTime": int(t), "endTime": now, "aggregateByTime": True}); k += len(q); time.sleep(len(q) / 20 * .06)
            for x in q:
                if x["coin"].startswith("@") or "/" in x["coin"]: continue
                first = first or x["time"]; h = x["time"] // 3600000; s = float(x["sz"]) * (1 if x["side"] == "B" else -1); r = out.setdefault((h, x["coin"]), [0, 0, 0, 0, float(x["startPosition"])])
                r[0] = float(x["startPosition"]) + s; r[1] += float(x["fee"]); r[2] += float(x["sz"]) * float(x["px"]); r[3] = float(x["px"])
            if len(q) < 2000: break
            if q[-1]["time"] - q[0]["time"] < 4 * 86400000: hft = True; break      # trades too fast to follow; a fact known from its first weeks
            t = q[-1]["time"] + 1
    except RuntimeError as e: print(a, e, flush=True); continue
    f.write_text(json.dumps({"n": k, "first": first, "hft": hft, "rows": [[h, c, *v] for (h, c), v in out.items()]}))
    if n % 25 == 0: print(n, k, flush=True)
print("done", flush=True)
