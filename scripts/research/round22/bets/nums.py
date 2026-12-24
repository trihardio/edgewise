"""Hourly quotes of published-number markets that traded, last 45 hours before the close -> data/pk/<series>.tsv in the layout of round 21's law.py. nums.py SERIES.."""
import sys, json, glob
from kal import get, ts, D
MK = D.parents[2] / "round21/wildcard/data/mk"; (D / "pk").mkdir(exist_ok=True)

for s in sys.argv[1:]:
    m = {x["t"]: x for f in glob.glob(f"{MK}/{s}_*.json") for l in open(f) if l.strip() for x in json.loads(l)["m"]}; f = D / f"pk/{s}.tsv"; done = D / f"pk/{s}.done"
    old = set(done.read_text().split()) if done.exists() else set(); todo = [x for x in m.values() if float(x["v"] or 0) > 0 and x["t"] not in old and x["st"] in ("greater", "greater_or_equal")]
    print(s, "markets", len(m), "to fetch", len(todo), flush=True)
    with open(f, "a") as F, open(done, "a") as G:
        for i, x in enumerate(todo):
            c = ts(x["c"]); o = max(ts(x["o"]), c - 162000); p = f"/historical/markets/{x['t']}/candlesticks" if x["c"] < "2026-11-04T12" else f"/series/{s}/markets/{x['t']}/candlesticks"
            try: j = get(p, start_ts=o, end_ts=c + 3600, period_interval=60)
            except RuntimeError as e: print(x["t"], str(e)[:80], flush=True); continue
            g = lambda q, k: q.get(k + "_dollars") or q.get(k) or ""
            for q in j.get("candlesticks", []):
                b, a, r = q["yes_bid"], q["yes_ask"], q["price"]
                F.write("\t".join(map(str, [x["t"], q["end_period_ts"], g(b, "close"), g(a, "close"), g(b, "high"), g(b, "low"), g(a, "high"), g(a, "low"), g(r, "low"), g(r, "high"), g(r, "mean"), q.get("volume_fp") or q.get("volume") or 0, q.get("open_interest_fp") or q.get("open_interest") or 0])) + "\n")
            G.write(x["t"] + "\n")
            if i % 200 == 199: F.flush(); G.flush(); print(s, i + 1, flush=True)
    print(s, "done", len(set(done.read_text().split())), flush=True)
