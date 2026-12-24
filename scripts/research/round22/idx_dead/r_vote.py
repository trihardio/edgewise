"""IDX Vote Book on one table: voters' accounts, yearly choice, votes and account of round 20's reviewer. Neural votes come from the five net sets refitted on the same table. r_vote.py old|new [lab]"""
import sys, pathlib; v = sys.argv[1]; D0 = pathlib.Path("scripts/research/round22/idx_dead/data").resolve(); sys.dont_write_bytecode = True; OUT = D0 / "out"; OUT.mkdir(exist_ok=True); S1 = D0 / f"mirror/{v}/scripts/research"
sys.path.insert(0, str(S1 / "round20/review_idx_improve"))
import ctypes, numpy as np, pandas as pd; from run2 import *
D = load(); d = D["days"]; nm = list(D["names"]); at = {n: k for k, n in enumerate(nm)}
def put(dd, cc, i, j, w):
    a = d.get_indexer(pd.DatetimeIndex(dd))[i]; b = np.array([at.get(c, -1) for c in cc])[j]; k = (a >= 0) & (b >= 0) & np.isfinite(w); o = np.full((len(d), len(nm)), np.nan, "float32"); o[a[k], b[k]] = w[k]; return pd.DataFrame(o).rank(axis=1, pct=True).to_numpy("float32")
if len(sys.argv) > 2: net = np.load(ME / "data/net_lab.npy")[:len(d)]; tag = v + "lab"
else:
    q = np.load(S1 / "round19/review_ml_idx/data/panel.npz"); f = np.load(S1 / "round19/review_ml_idx/data/facts.npz"); fi, fj = f["i"], f["j"]; dd, nn = q["days"], [str(c) for c in q["names"]]; net = 0; tag = v
    for s in "pqrsu": P_ = np.load(S1 / f"round19/review_ml_idx/data/pred_{s}.npy"); net = net + sum(put(dd, nn, fi, fj, P_[g]) for g in range(6)) / 30
out = {}; B = Book(D, net)
for l, wd in (("none", .5), ("0.9", .9), ("1.0", 1.)):
    B.S.L.set_wd(ctypes.c_double(wd)); B.weights(); W = B.target()                                        # the voters chosen stay the same; their accounts and the book get the harsher write-down
    if l == "none": np.savez(ME / "data/final_W.npz", W=W.astype("float32")); W0 = W
    r = B.run(W); show(f"{tag} {l}", r, d); out[l] = pd.Series(r["ret"], d)
B.S.L.set_wd(ctypes.c_double(.5)); r = B.run(W0, cx=2.); show(f"{tag} 2x costs", r, d); out["2x"] = pd.Series(r["ret"], d)
H = B.run(W0)["H"]; tr = D["tr"]; T = len(d); L = np.maximum.accumulate(np.where(tr, np.arange(T)[:, None], 0), 0); idle = np.arange(T)[:, None] - L; h = [(nm[j], str(d[t - 58].date()), round(float(H[t, j]), 3)) for t, j in zip(*np.where((idle == 59) & (H > 0)))]; print(tag, "held through 59 idle sessions (name, first idle day, weight)", h)
pd.DataFrame(out).to_parquet(OUT / f"V_{tag}.parquet")
