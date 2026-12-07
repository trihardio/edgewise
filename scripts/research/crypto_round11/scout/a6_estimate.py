"""Scout 2a: download estimate for data.binance.vision `metrics` 2021-12 .. 2026-11 for (i) the point-in-time top 100 perps and
(ii) every perp in the research list. One S3 delimiter listing (symbols) + local cache reads; no downloads.

Rule checked against 24 exact listings (a5_metrics_sample.json): metrics start = max(2021-12-01, first perp day) (BTCUSDT: 2020-09-01),
end = last traded day (delisted perps stop at their delisting). Size per file = measured mean zip size of those listings.
"""
import json

import numpy as np
import pandas as pd

import probe_lib as P

C = P.ROOT / "data/cache/binance_vision"
W0, W1 = pd.Timestamp("2021-12-01", tz="UTC"), pd.Timestamp("2026-11-30", tz="UTC")
CACHE_END = pd.Timestamp("2026-10-30", tz="UTC")
sample = json.loads((P.OUT / "a5_metrics_sample.json").read_text())
mb_per_file = sum(v["mb"] for v in sample.values()) / sum(v["n_files"] for v in sample.values())

_, pf, st = P.s3_list("data/futures/um/daily/metrics/", delimiter=True, max_pages=3)
arch = {x.rstrip("/").split("/")[-1] for x in pf}
print("symbols with a metrics folder on the archive:", len(arch), "status", st)

allp = json.loads((C / "perp_coin_symbols.json").read_text())
span = {}
for s in allp:
    d = pd.read_parquet(C / "perp_1h" / f"{s}.parquet", columns=["quote_volume"])
    d = d[d.quote_volume > 0]
    if len(d):
        span[s] = (d.index.min().normalize(), d.index.max().normalize())


def days(s):
    a, b = span[s]
    if b >= CACHE_END:          # still trading when the cache ends: the archive runs on to the window end
        b = W1
    a, b = max(a, W0), min(b, W1)
    return max(0, (b - a).days + 1)


# check the rule on the exact listings
chk = []
for s, v in sample.items():
    if s in span and v["n_files"]:
        a, b = span[s]
        a = max(a, pd.Timestamp("2020-09-01", tz="UTC") if s == "BTCUSDT" else W0)
        b = pd.Timestamp("2026-12-06", tz="UTC") if b >= CACHE_END else b
        chk.append((s, v["n_files"], max(0, (b - a).days + 1)))
print("rule vs exact, to 2026-12-06 (symbol, exact files, predicted):", [c for c in chk if c[1] != c[2]], "exact matches:", sum(c[1] == c[2] for c in chk), "of", len(chk))

inarch = [s for s in allp if s in span and s in arch]
res = {"archive_metrics_symbols": len(arch), "research_perps": len(allp), "research_perps_in_archive": len(inarch),
       "research_perps_not_in_archive": [s for s in allp if s not in arch][:40], "mb_per_file": round(mb_per_file, 4)}
res["all_perps"] = {"symbols": len(inarch), "files": int(sum(days(s) for s in inarch))}

mem = json.loads((C / "perp_members_100.json").read_text())
ms = {m: v for m, v in mem.items() if "2021-12" <= m <= "2026-10"}
union = sorted({s for v in ms.values() for s in v})
res["top100_pit"] = {"months": len(ms), "distinct_symbols": len(union), "in_archive": len([s for s in union if s in arch])}
res["top100_pit"]["files_full_life"] = int(sum(days(s) for s in union if s in arch and s in span))
# only the days inside the months a symbol is a member (strict point-in-time use)
mday = 0
for m, v in ms.items():
    t0 = pd.Timestamp(m + "-01", tz="UTC")
    n = (t0 + pd.offsets.MonthBegin(1) - t0).days
    mday += sum(1 for s in v if s in arch) * n
res["top100_pit"]["files_member_months_only"] = int(mday)
res["top100_now"] = {"symbols": len(ms[max(ms)]), "files": int(sum(days(s) for s in ms[max(ms)] if s in span and s in arch))}
for k in ("all_perps",):
    f = res[k]["files"]
    res[k].update({"mb": round(f * mb_per_file, 0), "minutes_at_20rps": round(f / 20 / 60, 1)})
t = res["top100_pit"]
for key in ("files_full_life", "files_member_months_only"):
    t[key.replace("files", "mb")] = round(t[key] * mb_per_file, 0)
    t[key.replace("files", "minutes_at_20rps")] = round(t[key] / 20 / 60, 1)
res["top100_now"].update({"mb": round(res["top100_now"]["files"] * mb_per_file), "minutes_at_20rps": round(res["top100_now"]["files"] / 20 / 60, 1)})
(P.OUT / "a6_estimate.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1)[:3000])
