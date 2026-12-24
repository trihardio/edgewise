"""Links again, with single wild days cut (returns at +-20%, residuals at +-3 sd): the lab does this and the claim's text does not say so. -> data/links2.parquet; then sig3.py = sig2.py on these links"""
import numpy as np, pandas as pd
from pathlib import Path
W = Path(__file__).parent / "data"; z = np.load(W / "base.npz"); days, R, P, MC, qr = (z[k] for k in ("days", "R", "P", "MC", "qr")); live = np.isfinite(P); mo = days.astype("datetime64[M]"); firsts = np.flatnonzero(np.r_[False, mo[1:] != mo[:-1]]); out = []
import duckdb
U = Path(__file__).resolve().parents[2] / "round19/us_factory/data"; y = duckdb.sql(f"select d,c from '{U}/yh.parquet' where sym='SPY' order by d").df(); s = pd.Series(y.c.values, y.d.values.astype("datetime64[D]")); s = s[~s.index.duplicated()]; sr = np.nan_to_num((s / s.shift(1) - 1).reindex(days).values)
for t0 in firsts[firsts >= 253]:
    if days[t0] < np.datetime64("2012-01-01"): continue
    w = slice(t0 - 252, t0); ok = np.flatnonzero((np.nan_to_num(MC[t0 - 5:t0]).max(0) >= 7e8) & (live[w].mean(0) > .8)); x = np.clip(R[w][:, ok].astype("f8"), -.2, .2)
    F = np.c_[np.ones(252), qr[w], sr[w], x.mean(1)]; e = x - F @ np.linalg.lstsq(F, x, rcond=None)[0]; g = e.std(0) > 1e-4; ok, e = ok[g], e[:, g]; e = np.clip(e / e.std(0), -3, 3); e -= e.mean(0); e /= np.sqrt((e * e).sum(0))
    C = e.T @ e; np.fill_diagonal(C, -1); C[C > .97] = -1; k = np.argpartition(-C, 25, axis=0)[:25]; ii = np.repeat(np.arange(len(ok))[None], 25, 0); v = C[k, ii]; m = v >= .2
    out.append(pd.DataFrame(dict(t0=t0, i=ok[ii[m]], j=ok[k[m]], w=v[m].astype("f4"))))
L = pd.concat(out); L.to_parquet(W / "links2.parquet"); print("links", len(L))
s = (Path(__file__).parent / "sig2.py").read_text().replace("links.parquet", "links2.parquet").replace("sig2.parquet", "sig3.parquet").replace("lead2.parquet", "lead3.parquet"); (Path(__file__).parent / "sig3.py").write_text(s)
