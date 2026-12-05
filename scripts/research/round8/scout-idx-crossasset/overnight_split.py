"""Round 8 scout, design dates only. Overnight lead, split into the opening gap and the session itself, 2021-2026
(IDX opens look real from 2020: share of open==high==low==close is 0.000-0.004 for liquid names; 2018-2019 5-11% flat, so skipped).
Predictors known before IDX open of session s: US bars dated <= s-1 (SPX, IXIC, EIDO) and Asian peers dated <= s-1 (N225, HSI, AXJO).
Targets per basket: gap = open_s/close_{s-1}-1, intra = close_s/open_s-1. Pearson r (daily, n~1400) and by-year r of intra."""
import numpy as np, pandas as pd, json
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld, asof_prior, BASK, C
S0 = pd.Timestamp("2021-01-01")
BASK2 = dict(BASK); BASK2["blue"] = ["BBCA.JK","BBRI.JK","BMRI.JK","BBNI.JK","ASII.JK","TLKM.JK"]
PRED = ["^GSPC","^IXIC","EIDO","^N225","^HSI","^AXJO"]
def tgt(tks):
    g, i = {}, {}
    for t in tks:
        d = pd.read_csv(C/(t+".csv"), index_col=0, parse_dates=True); d = d[d.index >= S0]; d = d[d.Volume > 0]
        g[t] = d.Open / d.Close.shift(1) - 1; i[t] = d.Close / d.Open - 1
    return pd.DataFrame(g).clip(-0.15, 0.15).mean(axis=1), pd.DataFrame(i).clip(-0.15, 0.15).mean(axis=1)
res = {}
for b, tks in BASK2.items():
    gap, intra = tgt(tks); D = gap.dropna().index
    row = {}
    for p in PRED:
        px = ld(p); r = np.log(px / px.shift(1)).dropna(); r = r[r.index >= S0]
        x = asof_prior(r, D, 1)
        df = pd.DataFrame({"x": x, "g": gap.reindex(D), "i": intra.reindex(D)}).dropna()
        yr = {int(y): round(q.x.corr(q.i), 2) for y, q in df.groupby(df.index.year)}
        row[p] = {"n": len(df), "r_gap": round(df.x.corr(df.g), 3), "r_intra": round(df.x.corr(df.i), 3), "intra_by_year": yr}
    res[b] = row
json.dump(res, open(C.parent/"overnight_split.json", "w"), indent=1)
for b, row in res.items():
    print(b, " ".join(f'{p}:gap{v["r_gap"]:+.2f}/intra{v["r_intra"]:+.2f}' for p, v in row.items()), "n", row["^GSPC"]["n"])
