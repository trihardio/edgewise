"""Why the 200-day gate never opened in Malaysia: which names have a zero or negative adjusted price?"""
import numpy as np, pandas as pd
from feat import *
for m in ("my", "hk"):
    A = load(m); dt = pd.DatetimeIndex(A["dates"]); c = A["c"]; b = np.isfinite(c) & (c <= 1e-6); j = np.where(b.any(0))[0]; print(m, "adjusted price at or below zero: names", len(j), [(A["codes"][x], int(b[:, x].sum()), str(dt[np.where(b[:, x])[0][-1]].date())) for x in j[:15]])
    C = ff(c); r = np.abs(C[1:] / C[:-1] - 1); q = np.argwhere(r > 2); print("moves over 200% a day", len(q), [(A["codes"][k], str(dt[t + 1].date()), round(float(C[t + 1, k] / C[t, k]), 1)) for t, k in q[:12]])
