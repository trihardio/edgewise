"""The Malaysian rule (rank score, no gate, 20 names, 40 days, 4 start days) in Singapore: all names, against only names alive at the end, against names alive at the end or listed after 2015."""
import numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks
from book import book, stats
warnings.filterwarnings("ignore"); A = load("sg"); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; yr = np.asarray(dt.year)
for kind, mn, Y0 in (("rank", 1e5, 2005), ("ret", 1e5, 2005), ("rank", 3e5, 2005)):
    s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); o = []
    for sel in (np.ones(len(dd), bool), dd < 0):
        out = []
        for off in (0, 10, 20, 30):
            days = np.arange(260 + off, T - 2, 40); F = facts(A, days, "sg"); R = forward(A, days, dd, L); ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= .05) & sel[None]
            S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), yr[days], Y0, kind); out.append(book(C, can, A["buy"], A["sell"], picks(np.where(ok, S, np.nan), days, 20, 2.5), dd, L, s0)[0])
        r = np.mean(out, 0); o.append([stats(r[(yr >= a) & (yr <= b)]) for a, b in ((2007, 2026), (2007, 2016), (2017, 2026))])
    print(kind, int(mn), "| all names", [(round(float(x["cagr"]), 1), round(float(x["sharpe"]), 2)) for x in o[0]], "| only today's names", [(round(float(x["cagr"]), 1), round(float(x["sharpe"]), 2)) for x in o[1]], "(2007-26, 07-16, 17-26)", flush=True)
