"""Targets of the IDX books at 1x and 2x costs, repaired table, refitted nets, doubtful opens of 2013-24 replaced by the day's average (as round22/portfolio/pairs_idx.py). Saves small arrays for ix.py."""
import sys, pathlib
import numpy as np
ME = pathlib.Path(__file__).resolve().parent; V = ME.parents[1] / "round22/review_idx_books_2"; sys.path.insert(0, str(V))
from vb import *
import vb
import os; NETS, IXD = os.environ.get("NETS", "new_refit"), os.environ.get("IXD", "ix")      # second set: NETS=new_p,new_q,new_r,new_s,new_u IXD=ix2
t = Table("new", NETS.split(",")); O0 = t.a["O"].copy(); bad = np.isin(t.src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, t.a["O"])
ME = pathlib.Path(__file__).resolve().parent; i0 = t.b0 - 260; print("T N", t.T, t.N, "from", t.days[i0], "share replaced by year", {int(y): round(float(bad[t.yr == y][:, :].sum() / max((t.a["tr"][t.yr == y] > 0).sum(), 1)), 2) for y in range(2011, 2027)})
OUT = ME / "data" / IXD; OUT.mkdir(exist_ok=True); sv = lambda n, x: np.save(OUT / f"{n}.npy", x)
for k in ("O", "F", "adj", "tk", "v20", "L", "C", "smp"): sv(k, t.a[k][i0:])
sv("raw_open", O0[i0:]); sv("vw", t.vw[i0:]); sv("src", t.src[i0:])
for k in ("nobuy", "nosell", "tr"): sv(k, t.a[k][i0:])
sv("pool", t.pool[i0:]); sv("rate", t.rate[i0:]); sv("days", t.days[i0:].to_numpy()); sv("names", np.array(t.names, str))
for cx in (1., 2.):
    B = Book(t, cx=cx); Wn = B.target(True); q = t.account(Wn, .01, cx=cx); show(f"vote sooner 1% cx{cx}", q, t); sv(f"W_vote_{cx:.0f}", Wn[i0:].astype("float32")); sv(f"r_vote_{cx:.0f}", q["ret"][i0:])
    raw = .5 * B.W[0][0] + .5 * B.W[1][0]; sv(f"W_voteraw_{cx:.0f}", raw[i0:].astype("float32")); sv(f"W_lead_{cx:.0f}", B.W[0][0][i0:].astype("float32"))
    on = np.ones(t.T, "uint8")
    for nm, v in (("three", (1, (1, 3, 4, 0))),):
        PL = np.zeros((t.T, t.N))
        for k in range(5): t.voter(1, v[1], off=k, W=PL, on=on, w=.2, sized=0, cx=cx)
        q = t.account(PL, .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cx=cx); show(f"{nm} cx{cx}", q, t); sv(f"W_{nm}_{cx:.0f}", PL[i0:].astype("float32")); sv(f"r_{nm}_{cx:.0f}", q["ret"][i0:])
