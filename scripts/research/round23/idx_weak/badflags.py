"""Bad company reports as flags in the format of flags.py -> data/badflags.parquet. Reports and facts of round21/idx_reports (first numbers as filed, dated by the upload). Only stocks trading Rp 1.5 bn a day when they filed.
Each fact is ranked against the liquid reports of the 365 days before. badsue = lowest fifth by profit surprise over price; badey = by quarter earnings yield; badroe = by return on equity; badall = lowest fifth of the mean of the
three and cash flow over assets; bad2 = lowest tenth of it. Until 60 sessions later (books.py also runs 20, 40 and 120). d0 = the session at whose close the file was readable."""
import pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; I = ME.parents[1] / "round21/idx_reports/data"
e = pd.read_parquet(I / "events.parquet", columns=["code", "t", "v20", "sue_p", "q4_p", "roe", "cfo_a", "x60"]); e = e[(e.v20 >= 1.5e9) & (e.t >= 0)].sort_values("t", kind="stable").reset_index(drop=True)
days = pd.DatetimeIndex(np.load(ME.parents[1] / "round20/idx_improve/data/np/idx.npy"))
t = e.t.to_numpy(); lo = np.searchsorted(t, t - 243); hi = np.searchsorted(t, t, "right"); P = {}
for c in ("sue_p", "q4_p", "roe", "cfo_a"):
    v = e[c].to_numpy(float); o = np.full(len(v), np.nan)
    for i in range(len(v)):
        w = v[lo[i]:hi[i]]; w = w[np.isfinite(w)]
        if np.isfinite(v[i]) and len(w) >= 60: o[i] = (w < v[i]).mean()
    P[c] = o
s = pd.DataFrame(P); m = s.mean(axis=1).where(s.notna().sum(axis=1) >= 3); mm = m.to_numpy(); r = np.full(len(m), np.nan)
for i in range(len(m)):
    w = mm[lo[i]:hi[i]]; w = w[np.isfinite(w)]
    if np.isfinite(mm[i]) and len(w) >= 60: r[i] = (w < mm[i]).mean()
F = []
for k, q in (("badsue", s.sue_p < .2), ("badey", s.q4_p < .2), ("badroe", s.roe < .2), ("badall", pd.Series(r) < .2), ("bad2", pd.Series(r) < .1), ("goodall", pd.Series(r) > .8)):
    x = e[q]; F.append(pd.DataFrame(dict(kind=k, code=x.code.to_numpy(), d0=days[np.minimum(x.t, len(days) - 1)], n=60, d1=pd.NaT, w=1.))); y = e.x60[q]; g = days.year.to_numpy()[np.minimum(x.t, len(days) - 1)]
    print(k, len(x), "60 sessions over the pool by year", {int(a): round(100 * float(b), 1) for a, b in y.groupby(g).mean().items()})
pd.concat(F, ignore_index=True).to_parquet(ME / "data/badflags.parquet")
