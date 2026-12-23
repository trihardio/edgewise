"""Options book pieces: round 19's engine on real Deribit trade prices, with the 'coins move as one' signal in place of (or next to) its DVOL signal."""
import warnings; warnings.filterwarnings("ignore")
import sys
import numpy as np, pandas as pd
import lib as cl
from lib import R19, D as DD, log, stat, years
from pathlib import Path
_l = sys.modules.pop("lib", None); sys.path.insert(0, str(R19 / "options"))
import simple as S
from simple import bk, SG, STR, HI
if _l is not None: sys.modules["lib"] = _l
F = pd.read_parquet(DD / "facts.parquet"); F["one"] = F[["corr30", "corrz", "corr90"]].rank(pct=True).mean(axis=1)
def pc(f, w=730, x=None):
    s = (F[f] if x is None else x).rolling(w, min_periods=180).rank(pct=True).shift(1)                       # known at the close of the day before
    return lambda D: s.reindex(D.index.tz_localize(None).normalize()).set_axis(D.index)
def ptl(fs, w=730):
    g = [pc(f, w) for f in fs]; return lambda D: sum(h(D) for h in g) / len(g)
HIr = lambda p: (lambda D: (2 * (p(D) - .25)).clip(0, 1)); LOr = lambda p: (lambda D: (2 * (.75 - p(D))).clip(0, 1)); DV = S.P
def nrm(x): x = x.copy(); x.index = x.index.tz_localize(None).normalize(); return x
