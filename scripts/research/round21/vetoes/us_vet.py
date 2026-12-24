"""Filing Drift and Insider Scorecard with bad-filing vetoes. us_vet.py <drift|insider> [random draws]"""
import sys, os, pathlib, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; bk, K = sys.argv[1], int(sys.argv[2]); E = pd.read_parquet(ME / "data/us_flags.parquet"); rng = np.random.default_rng(1)
PAPER = ["private sale 3.02", "deal + new people", "formD", "control 5.01"]; WIN = 63
SETS = {k: ([k], WIN) for k in E.kind.unique()} | {"paper sellers": (PAPER, 63), "nt 126": (["nt"], 126), "nt weak 252": (["nt weak"], 252), "mw 252": (["material weakness 8-K"], 252), "mission": (PAPER + ["nt", "nt weak", "material weakness 8-K"], 63), "dilution": (["private sale 3.02", "formD", "pipe", "prefunded", "offer", "s1", "resale", "shelf"], 63), "trouble": (["nt", "nt weak", "accounts wrong 4.02", "auditor 4.01", "delisting 3.01", "loan trouble 2.04", "forbearance"], 126)}
if bk == "drift":
    os.chdir(RR / "round20/review_us_fundamentals"); sys.path.insert(0, "."); import run1 as r; from book import *
    q = np.flatnonzero(r.base & (r.mc >= 5e7) & (r.mc < 3e8) & (r.GR["grand"] > .98) & (r.y >= 2014)); R = panel(); J, I = r.j[q], r.e0[q]; X = r.x[q]
    def f(keep=slice(None), cost=1.): q_ = q[keep]; return book(R, r.j[q_], r.e0[q_], r.GR["grand"][q_], cost * (r.ch[q_] + .0005), 21, 20)
    D = days; START = "2016"
else:
    os.chdir(RR / "round19/review_us_factory"); sys.path.insert(0, "."); import ins_gap as g; from ins_gap import *
    m = pd.read_pickle(O / "cmp.pkl"); x = fix(m[m.has], 1); S = {h: x[f"q{h}"].values for h in HOLD}; qq = pd.cut(x.mc, [0, 1e8, 3e8, 1e9, np.inf], labels=False); med = x.groupby(qq).hs.median(); x["cM"] = .0005 + np.maximum(x.half, x.hs.fillna(qq.map(med).astype(float)))
    J, I = x.j.values.astype(int), x.ent.values; D = days; START = "2014"; iw = np.log(IC); X = np.array([np.nan if (p_ is None or not np.isfinite(p_[5])) else p_[5] - np.exp(iw[min(e + 5, T - 1)] - iw[max(e - 1, 0)]) for p_, e in zip(x.path, x.ent)]); top = np.nan_to_num(x.q5.values) >= np.nanquantile(x.q5, .9)
    def f(keep=None, cost=1.): return (go(x, S, mult=cost, **({} if keep is None else dict(block=set(np.flatnonzero(~keep))))),)
def hit(kinds, w):
    e = E[E.kind.isin(kinds)].sort_values("k"); by = {j: g.k.values for j, g in e.groupby("j")}; o = np.zeros(len(J), bool)
    for n, (j, i) in enumerate(zip(J, I)):
        v = by.get(j)
        if v is not None: a = np.searchsorted(v, i - w, "right"); o[n] = a < len(v) and v[a] <= i
    return o
def st(o): s = pd.Series(o[0], pd.DatetimeIndex(D)[:len(o[0])])[START:"2026-12-21"]; e = (1 + s).cumprod(); return s, 100 * (e.iloc[-1] ** (252 / len(s)) - 1), s.mean() / s.std() * 252 ** .5, 100 * (1 - e / e.cummax()).max()
s0, c0, h0, d0 = st(f() if bk == "insider" else f()); print(bk, "base cagr %.1f sharpe %.2f dd %.1f" % (c0, h0, d0), "candidates", len(J), ((1 + s0).groupby(s0.index.year).prod().sub(1) * 100).round(1).to_dict(), flush=True); out = {"base": s0}; pool = np.ones(len(J), bool) if bk == "drift" else top
for n, (ks, w) in SETS.items():
    v = hit(ks, w); p = v & pool; a, z = X[p], X[pool & ~v]; a, z = a[np.isfinite(a)], z[np.isfinite(z)]
    if len(a) < 8: print(f"{n:24s} {len(a)} hits"); continue
    s, c1, h1, d1 = st(f(~v)); out[n] = s; d = s - s0; yr_ = d.groupby(d.index.year).sum(); t = (a.mean() - z.mean()) / np.sqrt(a.var() / len(a) + z.var() / len(z)); ln = f"{n:24s} flagged {len(a):4d} of {pool.sum()} earn {100 * a.mean():+.2f}% v rest {100 * z.mean():+.2f}% (t {t:+.1f}) | d_cagr {c1 - c0:+.1f} d_sh {h1 - h0:+.2f} dd {d1:.0f} years up {(yr_ > 0).sum()}/{(yr_ != 0).sum()}"
    if K:
        Z = []
        for _ in range(K): u = np.zeros(len(J), bool); u[rng.choice(np.flatnonzero(pool & ~v), min(p.sum(), (pool & ~v).sum()), replace=False)] = True; Z.append(st(f(~u))[1:3])
        Z = np.array(Z); ln += f" | random d_cagr {np.median(Z[:, 0]) - c0:+.1f}, real beats {100 * (Z[:, 0] < c1).mean():.0f}% / Sharpe {100 * (Z[:, 1] < h1).mean():.0f}%"
    print(ln, flush=True)
pd.DataFrame(out).to_parquet(ME / f"data/us_{bk}.parquet")
