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
groups = {g: [u for u in F if GROUP[u] == g] for g in dict.fromkeys(GROUP.values())}
