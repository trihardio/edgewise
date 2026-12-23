import re, runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(str(__import__("pathlib").Path(__file__).parent / "adr_home.py"))
x = g["x"]; import numpy as np, pandas as pd
from cef import st, yrs
for m, cost in ((".NS", .0035), (".KS", .0035), (".TW", .005)):
    z = x[x.m == m]
    for th in (.02, .03):
        for col, hold in (("oc", 1), ("oc1", 2)):
            s = z[z.s > th].copy(); mkt = z.groupby("d")[col].mean()
            day = (s.groupby("d")[col].mean() - cost); n = s.groupby("d").size(); w = np.minimum(n / 3, 1.0) / hold       # up to a third of the money a name, half the money a day when held two days
            r = (day * w).reindex(sorted(z.d.unique())).fillna(0)["2006":]; a = st(r); print(m, th, col, a, "trades", len(s), "net a trade %.2f" % (100 * (s[col].mean() - cost)), "| 2016 on", st(r["2016":]), "\n    ", yrs(r) if (th == .03 and hold == 2) else "")
