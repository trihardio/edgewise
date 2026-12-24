import sys, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"
q = pd.read_csv(H / "data/my_list.csv", dtype=str); c = next(x for x in q if "code" in x.lower()); m = next((x for x in q if "market" in x.lower()), None); q = q[~q[m].str.upper().str.contains("LEAP")] if m else q
n = sum(yh.day(f"{s}.KL", p1=946684800, pause=.1) is not None for s in q[c]); print("prices", n, "of", len(q))
