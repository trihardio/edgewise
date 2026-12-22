import os; os.environ["DEC"] = "1"
import json, urllib.request
from rv import *
for s in ("BTCUSDT", "TRXUSDT", "ZECUSDT", "SIRENUSDT"):     # the lab's December bars against the exchange
    r = json.loads(urllib.request.urlopen(f"https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1d&startTime=1796083200000&limit=21", timeout=30).read())
    a = pd.DataFrame({"open": [float(x[1]) for x in r], "close": [float(x[4]) for x in r], "taker": [float(x[10]) / float(x[7]) for x in r]}, pd.to_datetime([x[0] for x in r], unit="ms", utc=True))
    print(s, len(a), "max gap", float(max((a[k] - P[k].loc[a.index, s]).abs().max() / a[k].abs().max() for k in a)))
T = trend(); acc = 0; pk = 0
tops = {k: g for k, g in ((t, groups(uni(t))) for t in (40, 80, 150))}
past = pd.read_parquet("data/cells.parquet").loc["2020-09":"2025-12-31"]; best = set((past.mean() / past.std()).nlargest(10).index)
for s, st in enumerate(SETS):
    for q in QS:
        d = {t: day(sum(tops[t][k].fillna(0) for k in st).where(tops[t][st[0]].notna()), q) for t in (40, 80, 150)}
        for u, us in UN.items():
            b = sum(d[t] for t in us) / len(us)
            for h, hs in HS.items():
                w = sum(b.rolling(n, min_periods=1).mean() for n in hs) / len(hs); acc = acc + w / 126
                if f"{s}{u}{q}{h}" in best: pk = pk + w / 10
full = voltarget(acc + T)[0]
for nm, W, b in (("fixed v2", full, .002), ("fixed grid alone", acc, 0), ("rolling 2026 picks + trend", pk + T, 0), ("trend alone", T, 0)):
    f = simulate(W, "2022-01-01", band=b).ret; print(nm, "Dec 1-21 %.2f%%" % (100 * ((1 + f["2026-12"]).prod() - 1)), "| Nov %.2f%%" % (100 * ((1 + f["2026-11"]).prod() - 1)), "with real Nov positioning")
