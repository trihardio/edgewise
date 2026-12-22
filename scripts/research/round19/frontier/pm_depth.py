"""Can the NO book really be filled? Live order books of 250 open markets that fit the rule: price paid for $50, $150, $500 and $2,000 of NO against the last trade."""
import json, random, urllib.parse, datetime as T, numpy as np, pandas as pd
from dl_pm import g
now = T.datetime.now(T.timezone.utc); rows, cur = [], None
for _ in range(130):
    q = {"closed": "false", "volume_num_min": 200, "limit": 100, "end_date_min": (now + T.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ"), "end_date_max": (now + T.timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    x = g("https://gamma-api.polymarket.com/markets/keyset?" + urllib.parse.urlencode({**q, **({"after_cursor": cur} if cur else {})}))
    for m in x["markets"]:
        if m.get("gameStartTime") or "updown-" in m["slug"] or not m.get("clobTokenIds") or json.loads(m["outcomes"])[0] != "Yes": continue
        l = m.get("lastTradePrice") or 0
        if .05 <= l < .5 and (m.get("volume1wk") or 0) > 20: rows.append((m["id"], m["question"], l, m.get("bestBid"), m.get("bestAsk"), m["volumeNum"], json.loads(m["clobTokenIds"])[1], (m.get("events") or [{}])[0].get("id")))
    cur = x.get("next_cursor")
    if not cur: break
print(len(rows), "open markets fit now,", len({r[-1] for r in rows}), "events"); random.seed(1); out = []
for r in random.sample(rows, min(250, len(rows))):
    try: b = g(f"https://clob.polymarket.com/book?token_id={r[6]}")
    except RuntimeError: continue
    asks = sorted((float(a["price"]), float(a["size"])) for a in b.get("asks") or [])
    def px(usd):
        left, sh = usd, 0
        for p, s in asks:
            t = min(left, p * s); sh += t / p; left -= t
            if left < 1e-9: return usd / sh
        return np.nan
    out.append((r[2], r[5], 1 - r[2], *[px(u) for u in (20, 50, 150, 500, 2000)]))
d = pd.DataFrame(out, columns=["last", "vol", "no", 20, 50, 150, 500, 2000]); d.to_csv("data/pm_depth.csv", index=False)
for nm, z in (("all", d), ("vol<5k", d[d.vol < 5e3]), ("5k-50k", d[d.vol.between(5e3, 5e4)]), (">50k", d[d.vol > 5e4])): print(f"{nm:7s} n{len(z)}", " ".join(f"${u}: fillable {z[u].notna().mean():.0%} cents over last median {((z[u] - z.no) * 100).median():.1f} mean {((z[u] - z.no) * 100).mean():.1f} |" for u in (20, 50, 150, 500, 2000)))
