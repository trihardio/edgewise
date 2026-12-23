"""Futures engine from round 19 (real rolls, half spread and commission per market), shared helpers and the trial log.
Every logged version also leaves its daily result in data/Y (K=1) or data/Y2 (environment K=2: twice the costs), which mix.py reads."""
import os, re, sys, numpy as np, pandas as pd, net, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, str(net.D.parents[2] / "round19" / "macro"))
import lib as L
K = float(os.environ.get("K", 1)); YD = net.D / ("Y" if K == 1 else f"Y{K:g}"); YD.mkdir(exist_ok=True)
def sr(y): y = y.dropna(); return float(y.mean() / y.std() * np.sqrt(252)) if len(y) > 60 and y.std() > 0 else np.nan
def book(mk, start="1990"):
    m, p = L.load(ext=True); m = m.loc[mk]; p = {k: v[mk][start:] for k, v in p.items()}; return L.Book(m, p)
def single(b, f, lag=2, k=None, gross=False):
    """Per market pnl in units of its own daily vol, net of trade and roll costs. Position f is risk units known at the close of day t."""
    k = K if k is None else k; f = f.reindex(b.z.index).reindex(columns=b.z.columns); h = f.where(b.live).shift(lag).fillna(0); y = h * b.z
    if gross: return y
    v = b.vol.shift(1); tr = ((h / v).diff().abs() * v).fillna(0); return y - k * (tr + h.abs() * (2 * b.ryr / 252)) * b.cv
LOG = net.D.parent / "trials.csv"
def log(fam, ver, y, note=""):
    ver = str(ver).replace(",", ";"); y.rename("ret").to_frame().to_parquet(YD / (re.sub(r"[^\w.+-]+", "_", f"{fam}~{ver}") + ".parquet"))
    if K != 1: return
    old = LOG.read_text() if LOG.exists() else ""
    if f"\n{fam},{ver}," in old: return            # a rerun of the same version is not a new trial
    with open(LOG, "a") as fh:
        if not old: fh.write("family,version,start,end,sharpe,sr_before2010,sr_10_17,sr_18_26,note\n")
        fh.write(f"{fam},{ver},{y.first_valid_index()},{y.last_valid_index()},{sr(y):.3f},{sr(y[:'2009']):.3f},{sr(y['2010':'2017']):.3f},{sr(y['2018':]):.3f},{note}\n")
