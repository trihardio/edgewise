"""Bar sanity (by year) on the panel and IHSG, plus event COUNTS per year for the families (no returns are read).
Writes sanity.json."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[3] / "src"))
import common as C

st = C.load_stocks()
ih = C.load_ihsg()
yr = lambda d: C.dstr(d)[:4]
rows = []
for S in st.values():
    pc = np.r_[np.nan, S.c[:-1]]
    liq = S.val20 >= 5e9
    rows.append(pd.DataFrame({"y": [yr(d) for d in S.day], "liq": liq, "flat": S.h == S.l, "oc": S.o == S.c,
                              "o0": ~(S.o > 0), "v0": S.v <= 0, "jump": np.abs(S.c / pc - 1) > 0.5,
                              "lock": S.lock_dn & S.elig, "elig": S.elig}))
B = pd.concat(rows)
L = B[B.liq]
san = L.groupby("y")[["flat", "oc", "o0", "v0", "jump"]].mean().mul(100).round(2)
san["liquid_stock_days"] = L.groupby("y").size()
allv = B.groupby("y")[["v0"]].mean().mul(100).round(1).rename(columns={"v0": "v0_all_pct"})
san = san.join(allv)
ihy = pd.Series([yr(d) for d in ih.index], index=ih.index)
ihs = pd.DataFrame({"sessions": ihy.value_counts().sort_index(),
                    "zero_or_nan": pd.Series((~(ih > 0)).groupby(ihy.values).sum()),
                    "unchanged": pd.Series((ih.diff() == 0).groupby(ihy.values).sum())})
# F1 trigger counts
r1 = ih.pct_change()
r3 = ih / ih.shift(3) - 1
low20 = ih <= ih.rolling(20).min()
t1 = r1 <= -0.025
t2 = (r3 <= -0.05) & low20
f1 = pd.DataFrame({"T1_days": t1.groupby(ihy.values).sum(), "T2_days": t2.groupby(ihy.values).sum()})
# F2 lock counts on eligible stocks
lk = B[B.lock].groupby("y").size().rename("arb_locks_eligible")
# F4 breaks
days = ih.index.to_numpy()
wd = lambda d: (int(d) + 3) % 7  # 1970-01-01 was a Thursday -> Monday = 0
brk = []
for a, b in zip(days[:-1], days[1:]):
    missing = [x for x in range(a + 1, b) if wd(x) < 5]
    if missing:
        brk.append({"last": int(a), "y": yr(a), "weekdays_missing": len(missing)})
BR = pd.DataFrame(brk)
f4 = BR.groupby("y").agg(breaks=("last", "size"), long_breaks_3plus=("weekdays_missing", lambda s: int((s >= 3).sum())))
out = {"bars_liquid_pct_by_year": san.reset_index().to_dict("records"),
       "ihsg_by_year": ihs.reset_index(names="y").to_dict("records"),
       "f1_trigger_days": f1.reset_index(names="y").to_dict("records"),
       "f2_arb_locks": lk.reset_index().to_dict("records"),
       "f4_breaks": f4.reset_index().to_dict("records"),
       "stocks": len(st)}
json.dump(out, open(C.OUT / "sanity.json", "w"), indent=1, default=int)
print(san.to_string())
