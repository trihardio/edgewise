"""Checks: the additions switched off give round 22's own numbers; the bills and netted reading give the crash reviewer's."""
from base23 import *
W = world(); T = W[2]; print(T[["years", "mean", "vol", "a", "b", "c", "plan", "x2"]].astype(float).mul([1, 100, 100, 100, 100, 100, 100, 100]).round(1).to_string())
for a, (cap, fc, fu) in ACC.items():
    r = row(W, a, M.N6, cap, fc, fu); n = row(W, a, M.N6, cap, fc, fu, read="net", tested=False); k = row(W, a, M.N6, cap, fc, fu, read="net", keep=KEEP[a])
    print(a, "| round 22 reading: plan", r["plan"], r["bad"], r["half"], "2x", r["plan2"], "tested", r["t_yr"], r["t_sr"], r["t_dd"], r["t_x2"], "| netted", n["plan"], n["bad"], n["half"], "| netted + bills", k["plan"], k["bad"], k["half"], "tested", k["t_yr"], "| added", add(k, r), add(k, n), flush=True)
