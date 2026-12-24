"""Second source: the same companies in round 19's other Yahoo download (rescue_stocks, adjusted closes). Prints member days where the two returns differ."""
import numpy as np, pandas as pd
from walk import D
z = np.load(D / "ndx.npz"); O19 = D.parents[2] / "round19"; u = np.load(O19 / "rescue_stocks/data/us.npz", allow_pickle=True); print({k: u[k].shape for k in u.files})
ysym = np.load(O19 / "us_factory/data/meta.npz")["YS"].astype(str); days = z["days"]; sy = {s: i for i, s in enumerate(u["sym"].astype(str))}; ud = u["days"].astype("datetime64[D]") if "days" in u.files else pd.to_datetime(u["day"]).values.astype("datetime64[D]")
C = u["C"]; ix = np.searchsorted(ud, days); ok = (ix < len(ud)); ok[ok] = ud[ix[ok]] == days[ok]; R, M = z["R"], z["M"]; tot = 0; out = []
for k in range(len(z["key"])):
    s = ysym[z["j"][k]] if z["j"][k] >= 0 else z["key"][k]
    if s not in sy: continue
    c = np.full(len(days), np.nan); c[ok] = C[ix[ok], sy[s]]; r = c / pd.Series(c).ffill().shift(1).values - 1; d = np.where(M[:, k], R[:, k] - r, np.nan); tot += np.isfinite(d).sum()
    for t in np.flatnonzero(np.abs(d) > .03): out.append((str(days[t]), str(z["name"][k]), round(float(R[t, k]), 3), round(float(r[t]), 3)))
print(tot, "member days compared of", M.sum(), "; differ by over 3 points:", len(out)); print(pd.Series([x[1] for x in out]).value_counts().head(25).to_dict()); print(out[:60])
