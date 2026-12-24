"""First look: does money flowing into leveraged funds tell the next days, beyond the past return it chases? Gross Sharpe by group and half, sign = FADE the flow."""
import pandas as pd, numpy as np, warnings
from fam import *
warnings.filterwarnings("ignore"); p = pd.read_pickle(D / "panel.pkl"); r = p["ret"]; r = r.where(r.notna()).loc["2006-07":]
vol = r.rolling(60, min_periods=40).std(); G = p["gross"].reindex(r.index)
def z(x, n=250): return ((x) / x.rolling(n, min_periods=120).std()).clip(-3, 3)
def book(sig, hold, lag, cols):  # lag 1 = filled tonight's close (not possible), 2 = next close
    w = (sig / vol * .1 / 16).rolling(hold, min_periods=1).mean(); w = w[cols]; return (w.shift(lag) * r[cols]).mean(axis=1), w
def sh(x): x = x.dropna(); return round(float(x.mean() / x.std() * 252 ** .5), 2) if len(x) > 100 and x.std() > 0 else np.nan
def alpha(y, x):
    d = pd.concat([y, x], axis=1).dropna(); d = d[(d != 0).any(axis=1)]; X = np.c_[np.ones(len(d)), d.iloc[:, 1]]; Y = d.iloc[:, 0].values; b = np.linalg.lstsq(X, Y, rcond=None)[0]; e = Y - X @ b; return round(float(b[0] / np.sqrt(np.linalg.inv(X.T @ X)[0, 0] * e.var())), 1)
groups = {g: [u for u in F if GROUP[u] == g] for g in dict.fromkeys(GROUP.values())}; rows = []
for n in (1, 5, 20):
    S = {"flow": z(p["flow"].rolling(n).sum() / G.shift(n)), "ssi": z(p["ssi"].rolling(n).sum()), "lean": z((p["net"] / G).diff(n)), "gflow": z(((p["gflow"].rolling(n).sum() / G.shift(n)) - (p["gflow"].rolling(n).sum() / G.shift(n)).rolling(250, min_periods=120).mean())), "rev": z(r.rolling(n).sum() / vol)}
    for g, c in groups.items():
        for hold in ((1, 5) if n < 20 else (5, 20)):
            rv = book(-S["rev"], hold, 1, c)[0]
            for k in S:
                a, w = book(-S[k], hold, 1, c); b = book(-S[k], hold, 2, c)[0]; tn = (w.diff().abs().mean(axis=1) / w.abs().mean(axis=1)).median()
                rows.append((g, k, n, hold, sh(a[:"2016"]), sh(a["2017":]), sh(b[:"2016"]), sh(b["2017":]), alpha(a, rv), round(float(tn), 2)))
t = pd.DataFrame(rows, columns="grp sig n hold s1a s1b s2a s2b tvsrev turn".split()); t.to_csv(D / "s1.csv", index=False)
q = t[t.sig != "rev"].copy(); q["m"] = np.minimum(q.s2a.abs(), q.s2b.abs()) * np.where(np.sign(q.s2a) == np.sign(q.s2b), 1, -1); print(q.sort_values("m", ascending=False).head(28).to_string(index=False))
print("cells", len(q), "same sign both halves %.2f" % (q.m > 0).mean())
