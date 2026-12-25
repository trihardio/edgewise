"""Voters with a free calendar, keep rank and pool (round 22 lab's eng.so), on the same table as prep_ix.py. table(): the reviewer's table with doubtful opens replaced; voter(): planned holdings of one slots book, summed over its start days."""
import sys, pathlib, ctypes as C
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; V = ME.parents[1] / "round22/review_idx_books_2"; sys.path.insert(0, str(V))
import vb
E = C.CDLL(str(ME.parents[1] / "round22/idx_books_2/data/eng.so")); P = vb.P; d_ = C.c_double
def table(tab="new", nets=("new_refit",)):
    t = vb.Table(tab, list(nets)); bad = np.isin(t.src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, t.a["O"]); t.cpx = np.nan_to_num(t.a["tk"] / t.a["F"], nan=.02, posinf=.02); t.i0 = t.b0 - 260; return t
def voter(t, score, K=3, keep=12, every=5, pool=None, gate=0, cx=1., offs=None, sized=0):
    ok = t.pool if pool is None else t.pool & pool; rk = vb.A(pd.DataFrame(np.where(t.pool, score, np.nan)).rank(axis=1, ascending=False, method="first").fillna(0).to_numpy("int32")); top = vb.A(vb.core.order(score, ok, 15)); W = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8"); offs = range(every) if offs is None else offs; rs = []
    for k in offs:
        out, turn = np.zeros(t.T), np.zeros(t.T); E.weekly(C.byref(t.m), t.w0, t.T, t.w0 + k, every, P(rk), P(top), top.shape[1], P(t.gate[gate]), K, keep, d_(cx), sized, 1, None, P(out), None, P(on), P(turn), P(W)); rs.append(out)
    return W[t.i0:] / len(offs), np.array(rs)[:, t.i0:]
