"""Bar sanity on both hourly sources (prices and volumes only; no signal or return statistic). Writes sanity.json."""
from __future__ import annotations

import json
from collections import Counter
from multiprocessing import Pool

import numpy as np

from data import OUT, annotate, kb, live_codes, raw_bars


def one(args):
    code, src = args
    df = raw_bars(code, src)
    if df is None:
        return code, src, None
    a = annotate(df, src)
    yr = a.index.tz_convert("Asia/Jakarta").year
    res = {}
    for y in sorted(set(yr)):
        s = a[yr == y]
        res[int(y)] = {"bars": len(s), "flat": int((s.high == s.low).sum()), "o_eq_c": int((s.open == s.close).sum()),
                       "zero_vol": int((s.volume <= 0).sum()), "zero_vol_non9": int(((s.volume <= 0) & (s.hour != 9)).sum()),
                       "auction_flat": int(((s.high == s.low) & s.auction).sum()), "auction": int(s.auction.sum()),
                       "days": int(s.dayn.nunique())}
    hours = Counter(a.hour.tolist())
    bpd = Counter(a.groupby("dayn").size().tolist())
    j = len(kb.jumps(df))
    return code, src, {"years": res, "hours": dict(hours), "bpd": dict(bpd), "jumps": j}


if __name__ == "__main__":
    jobs = [(c, "kaggle") for c in kb.codes("hourly")] + [(c, "live") for c in live_codes()]
    with Pool(8) as p:
        rows = p.map(one, jobs, chunksize=8)
    summ = {}
    for src in ("kaggle", "live"):
        rs = [r for c, s, r in rows if s == src and r]
        miss = [c for c, s, r in rows if s == src and not r]
        yrs: dict = {}
        for r in rs:
            for y, v in r["years"].items():
                t = yrs.setdefault(y, Counter())
                t.update(v)
        hours, bpd = Counter(), Counter()
        for r in rs:
            hours.update(r["hours"])
            bpd.update(r["bpd"])
        summ[src] = {"files": len(rs), "missing_or_empty": miss,
                     "by_year": {y: {**dict(v), "flat_share": round(v["flat"] / v["bars"], 3),
                                     "o_eq_c_share": round(v["o_eq_c"] / v["bars"], 3),
                                     "zero_vol_non9_share": round(v["zero_vol_non9"] / v["bars"], 4),
                                     "auction_flat_share": round(v["auction_flat"] / max(v["auction"], 1), 3)}
                                 for y, v in sorted(yrs.items())},
                     "hours": dict(sorted(hours.items())), "bars_per_day": dict(sorted(bpd.items())),
                     "stocks_with_jumps": sum(r["jumps"] > 0 for r in rs)}
    (OUT / "sanity.json").write_text(json.dumps(summ, indent=1, default=str))
    for src, s in summ.items():
        print(src, "files", s["files"], "missing", len(s["missing_or_empty"]), "jumps", s["stocks_with_jumps"])
        print(" hours", s["hours"])
        print(" bpd", s["bars_per_day"])
        for y, v in s["by_year"].items():
            print(" ", y, v["bars"], "flat", v["flat_share"], "o=c", v["o_eq_c_share"], "zv!9", v["zero_vol_non9_share"],
                  "auct_flat", v["auction_flat_share"], "days", v["days"])
