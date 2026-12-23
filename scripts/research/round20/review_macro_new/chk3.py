"""Does the lab's engine see the future? Run it on data cut at a date and compare the weights up to that date with the published ones. Reads the lab's folder, writes nothing there."""
import sys, ast, pathlib, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
LAB = pathlib.Path(__file__).resolve().parent.parent / "macro_new"; sys.path.insert(0, str(LAB)); CUT = pd.Timestamp(sys.argv[1]); real = pd.read_parquet
def cut(p, *a, **k):
    d = real(p, *a, **k); ix = d.index
    if isinstance(ix, pd.MultiIndex): return d[pd.DatetimeIndex(ix.get_level_values(-1)) <= CUT] if "esr" in str(p) else d
    if "day" in d: return d[pd.to_datetime(d.day) <= CUT]
    return d[pd.to_datetime(ix) <= CUT] if isinstance(ix, pd.DatetimeIndex) or "datetime" in str(ix.dtype) else d
full = real(LAB / "data/phys_weights.parquet"); full.columns = [ast.literal_eval(c) if isinstance(c, str) else c for c in full.columns]
pd.read_parquet = cut
import phys
S = phys.sources(); S = {k: v for k, v in S.items() if v[2] <= CUT.year}
_, _, o = phys.build(S, cap=1.0); w = pd.concat({k: v[1] for k, v in o.items()}, axis=1)["1998":CUT]; w = w[w.index.dayofweek < 5]
f = full.reindex(index=w.index); f = f[[c for c in f.columns if c in list(w.columns)]]; g = w[list(f.columns)]
d = (f.fillna(0) - g.fillna(0)).abs(); print("cut", CUT.date(), "days", len(w), "largest weight difference", float(d.max().max()), "days that differ by over 0.001:", int((d.max(axis=1) > 1e-3).sum()), "first", str(d.index[(d.max(axis=1) > 1e-3)][:1]))
