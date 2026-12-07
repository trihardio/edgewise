"""Scout 2a: first/last key, file count, total size for chosen data.binance.vision prefixes (full listing of that symbol folder)."""
import json
import re
import sys

import probe_lib as P

root_k, root_p, _ = P.s3_list("", delimiter=True, max_pages=1)
print("root keys:", [k[0] for k in root_k][:14])
for pre in ["data2/", "data3/"]:
    k, pf, st = P.s3_list(pre, delimiter=True, max_pages=1)
    print(pre, st, [x[len(pre):] for x in pf][:20], [x[0] for x in k][:5])

targets = json.loads(sys.argv[1]) if len(sys.argv) > 1 else []
res = {}
for pre in targets:
    k, pf, st = P.s3_list(pre, delimiter=False, max_pages=60)
    zips = [x for x in k if x[0].endswith(".zip")]
    sizes = sorted(x[1] for x in zips)
    dates = sorted(re.findall(r"(\d{4}-\d{2}(?:-\d{2})?)\.zip$", x[0])[0] for x in zips if re.findall(r"(\d{4}-\d{2}(?:-\d{2})?)\.zip$", x[0]))
    r = {"status": st, "n_zip": len(zips), "first": dates[0] if dates else None, "last": dates[-1] if dates else None,
         "total_mb": round(sum(sizes) / 1e6, 2), "median_kb": round(sizes[len(sizes) // 2] / 1e3, 1) if sizes else None,
         "max_kb": round(sizes[-1] / 1e3, 1) if sizes else None, "sub_prefixes": [x[len(pre):] for x in pf][:6],
         "first_key": zips[0][0] if zips else None}
    res[pre] = r
    print(pre, r, flush=True)
(P.OUT / "a2_ranges.json").write_text(json.dumps(res, indent=1))
