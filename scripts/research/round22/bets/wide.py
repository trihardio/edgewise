"""Every settled "above X" market of six Kalshi categories since 4 November 2026 with hourly quotes of its last 50 hours. wide.py list SERIESFILE | wide.py quotes"""
import sys, json, time, pandas as pd
from kal import get, ts, fl, D
A = ts("2026-11-04T12:00:00"); Z = ts("2026-12-24T00:00:00"); P = D / "wide"; P.mkdir(exist_ok=True)
if sys.argv[1] == "list":
    cats = {"Economics", "Companies", "Transportation", "Health", "Science and Technology", "Entertainment"}; S = [(s["ticker"], s["category"], s.get("frequency"), s.get("fee_type"), s.get("fee_multiplier")) for s in json.load(open(sys.argv[2]))["series"] if s["category"] in cats]
    f = P / "list.jsonl"; done = {json.loads(l)["s"] for l in open(f)} if f.exists() else set(); print("series", len(S), "done", len(done), flush=True)
    with open(f, "a") as F:
        for i, (s, c, fr, ft, fm) in enumerate(S):
            if s in done: continue
            R, cur = [], ""
            while True:
                j = get("/markets", series_ticker=s, status="settled", min_close_ts=A, max_close_ts=Z, limit=1000, cursor=cur)
                R += [[m["ticker"], m["event_ticker"], ts(m["open_time"]), ts(m["close_time"]), m["result"], m.get("strike_type"), m.get("floor_strike"), fl(m.get("volume_fp")), str(m.get("expiration_value"))[:30], bool(m.get("early_close_condition")), m.get("title", "")[:90]] for m in j["markets"]]; cur = j.get("cursor") or ""
                if not cur or not j["markets"]: break
            F.write(json.dumps({"s": s, "cat": c, "fr": fr, "fee": ft, "mult": fm, "m": R}) + "\n")
            if i % 250 == 249: F.flush(); print(i + 1, s, flush=True)
    print("done", flush=True)
else:
    L = pd.DataFrame([(j["s"], j["cat"], j["fee"], j["mult"], *m) for j in map(json.loads, open(P / "list.jsonl")) for m in j["m"]], columns="s cat fee mult t e open close r st f vol x early title".split()); L.to_parquet(P / "list.parquet")
    L = L[L.st.isin(["greater", "greater_or_equal"]) & (L.vol > 0) & L.r.isin(["yes", "no"])].sort_values("close"); print("markets", len(L), "series", L.s.nunique(), "events", L.e.nunique(), flush=True); R = []
    L["b"] = L.close // 21600
    for b, g in L.groupby("b"):
        for i in range(0, len(g), 100):
            h = g[i:i + 100]; j = get("/markets/candlesticks", market_tickers=",".join(h.t), start_ts=int(b) * 21600 - 180000, end_ts=int(b + 1) * 21600, period_interval=60)
            for m in j.get("markets", []):
                for c in m["candlesticks"]: R.append((m["market_ticker"], c["end_period_ts"], fl(c["yes_bid"]["close_dollars"]), fl(c["yes_ask"]["close_dollars"]), fl(c["volume_fp"])))
    q = pd.DataFrame(R, columns="t ts bid ask vol".split()); q.to_parquet(P / "q.parquet"); print("rows", len(q), "markets", q.t.nunique(), flush=True)
