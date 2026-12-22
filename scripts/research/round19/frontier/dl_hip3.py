"""Builder perps on Hyperliquid (stocks, indices, metals): every coin on every builder venue, daily bars whole life, hourly bars last 5,000, hourly funding whole life."""
import json, time, hl
O = hl.D / "hip3"; O.mkdir(exist_ok=True); now = int(time.time() * 1000)
dx = [x["name"] for x in hl.post({"type": "perpDexs"})[1:]]; todo = []
for d in dx:
    m = hl.post({"type": "metaAndAssetCtxs", "dex": d})
    for u, c in zip(m[0]["universe"], m[1]): todo.append((float(c["dayNtlVlm"]), u["name"], u))
todo.sort(key=lambda x: -x[0]); json.dump([(v, n, u) for v, n, u in todo], open(hl.D / "hip3_meta.json", "w"))
print(len(dx), "venues", len(todo), "coins", sum(1 for t in todo if t[2].get("isDelisted")), "delisted", flush=True)
for v, n, u in todo[:26]:
    f = O / (n.replace(":", "_") + ".json")
    if f.exists(): continue
    r = {iv: hl.post({"type": "candleSnapshot", "req": {"coin": n, "interval": iv, "startTime": 1690000000000 if iv != "1h" else now - 5000 * 3600000, "endTime": now}}, 60) for iv in ("1d", "1h")}
    r = {k: [[x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]] for x in q] for k, q in r.items()}
    if not r["1d"]: continue
    fu, t = [], r["1d"][0][0]
    while True:
        q = hl.post({"type": "fundingHistory", "coin": n, "startTime": t, "endTime": now}, 25)
        fu += [[x["time"], x["fundingRate"], x["premium"]] for x in q]
        if len(q) < 500: break
        t = q[-1]["time"] + 1
    f.write_text(json.dumps({**r, "fund": fu})); print(n, len(r["1d"]), len(r["1h"]), len(fu), flush=True)
print("done", flush=True)
