"""Print the rules of every strategies/<prefix>*.yaml in short form."""
import glob
import os
import sys

import yaml

for p in sys.argv[1:]:
    for f in sorted(glob.glob(f"strategies/{p}*.yaml")):
        s = yaml.safe_load(open(f, encoding="utf-8"))
        print("##", os.path.basename(f)[:-5], "|", s.get("status"), s.get("timeframe"), "| params", s.get("params"), "| costs", s.get("costs"),
              "| sym", s.get("symbols"), "| from", s.get("start"), "| ranks", bool(s.get("coin_ranks")), s.get("min_bars"))
        for k, v in (s.get("indicators") or {}).items():
            print(f"   {k} = {v}")
        for k in ("long", "short", "entry", "exit", "risk", "filters"):
            if s.get(k):
                print(f"  {k}: {s[k]}")
