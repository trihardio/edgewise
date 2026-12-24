"""Tests of the rebuilt claim. `tests.py a|b|c` runs one part (each about a minute); output goes to data/tests_<part>.txt through the shell."""
from engine import *
import pandas as pd
p = load(); d = p["days"]; T = len(d); tk = p["tk"].astype(str); q = np.zeros(T); q[1:] = p["Q"][1:] / p["Q"][:-1] - 1; C = p["C"].astype(float)
base = p["M"] & np.isfinite(C); bil = pd.read_parquet(D / "data/yh/BIL.parquet").adj_close.reindex(pd.DatetimeIndex(d)).ffill().pct_change().fillna(0).values
i0 = np.searchsorted(d, np.datetime64("2014-01-01")); QK = q[i0:]; DK = d[i0:]
def lever(r):
    """QQQ at the swings of r; borrowed money costs bills + 0.5% a year"""
    L = r.std() / QK.std(); return L * QK - (L - 1) * bil[i0:] - max(L - 1, 0) * .005 / 252
def show(nm, r, extra=""):
    a, t, b = alpha(r - bil[i0:], QK - bil[i0:]); s = stat(DK, r); e = stat(DK, lever(r)); print(f"{nm:44s} {s['cagr']:5.1f}% sh {s['sharpe']:.2f} dd {s['dd']:.0f} vol {s['vol']:.0f} alpha {a} t {t} beta {b} | QQQ same swings {e['cagr']}% {extra}", flush=True); return s
def period(r, a, b): k = (DK >= np.datetime64(a)) & (DK < np.datetime64(b)); al, t, be = alpha((r - bil[i0:])[k], (QK - bil[i0:])[k]); return f"{a[:4]}-{int(b[:4]) - 1}: {stat(DK[k], r[k])['cagr']}% (QQQ {stat(DK[k], QK[k])['cagr']}) alpha {al} t {t}"
part = sys.argv[1]
if part == "a":                                           # headline, its variants, the simple form
    g = np.load(D / "data/grid.npz"); R = g["R"]; info = g["info"]; N = info[:, 1].astype(int); _, r, pick = chain(R, d); show("QQQ", QK); show("chain, my rebuild", r); print("  ", stat(DK, r)["years"]); print("   ", " | ".join(period(r, a, b) for a, b in (("2014-01-01", "2020-01-01"), ("2020-01-01", "2027-01-01"), ("2021-01-01", "2026-01-01"), ("2014-01-01", "2026-01-01"))))
    y = DK.astype("datetime64[Y]").astype(int) + 1970; print("   without 2020:", stat(DK[y != 2020], r[y != 2020])["cagr"], "without 2020 and 2026:", stat(DK[(y != 2020) & (y != 2026)], r[(y != 2020) & (y != 2026)])["cagr"], "QQQ", stat(DK[(y != 2020) & (y != 2026)], QK[(y != 2020) & (y != 2026)])["cagr"])
    show("average of all versions", R[:, i0:].mean(0))
    for n in NS: show(f"average of versions with N={n}", R[N == n][:, i0:].mean(0)); show(f"chain among N={n}", chain(R[N == n], d)[1])
    show("chain among N>=5", chain(R[N >= 5], d)[1]); show("chain, last 3 years only", chain(R, d, back=3)[1]); show("chain, last 1 year only", chain(R, d, back=1)[1])
    one = dict(ns=(3,), ss=(5,), only_u=(0,), wts=(0,), sets={"6m": SETS["6m"]})
    for nm, kw in (("simple form", {}), ("simple, 2x costs", dict(cost=1e-3)), ("simple, filled at next open", dict(F2=p["O"].astype(float))), ("simple, one session later", dict(delay=2)), ("simple, ten sessions late", dict(delay=10))):
        X, inf = run(p, **one, **kw); j = [i for i, x in enumerate(inf) if x[3] == 3][0]; show(nm, X[j][i0:].astype(float), f"turnover {inf[j][6]}"); 
        if nm == "simple form": print("  ", stat(DK, X[j][i0:].astype(float))["years"]); pd.Series(X[j][i0:], DK.astype("datetime64[ns]"), name="ret").rename_axis("date").to_csv(D / "data/simple_mine.csv")
if part == "b":                                           # what carries it: names, and swings instead of strength
    f = strengths(C, q); rr = np.full_like(C, np.nan); rr[1:] = C[1:] / C[:-1] - 1; vol = np.sqrt(rmean(rr ** 2, 126, 100)); S6 = {"6m": SETS["6m"]}; kw = dict(ns=(3, 5), ss=(5,), only_u=(0,), wts=(0, 1), f=f)
    def ch(ok=None, f=f, lab=""):
        k = dict(kw, f=f); X, inf = run(p, ok=ok, **k); r = chain(X, d)[1]; return r, X, inf
    r, X, inf = ch(); show("small grid (36 versions), chain", r); show("  its simple form", X[[i for i, x in enumerate(inf) if x[:6] == ("6m", 3, 5, 3, 0, 0)][0]][i0:].astype(float))
    for out in (["NVDA"], ["TSLA"], ["MU"], ["SNDK"], ["NVDA", "TSLA", "MU"], ["NVDA", "TSLA", "MU", "SNDK", "WDC", "STX", "PLTR"], ["SPCX"]): show("without " + " ".join(out), ch(ok=base & ~np.isin(tk, out))[0])
    fv = {k: vol for k in f}; show("3 to 5 most jumpy names, no strength", ch(f=fv)[0])
    top = np.array([np.nan_to_num(np.where(base[t], vol[t], np.nan), nan=-1).argsort()[::-1][:30] for t in range(T)]); jm = np.zeros_like(base); np.put_along_axis(jm, top, True, 1); jm &= base; rng = np.random.default_rng(1)
    lone = {"x": ("r126",)}
if part == "c":                                           # luck: strength histories swapped between companies of like swings
    f = strengths(C, q); rr = np.full_like(C, np.nan); rr[1:] = C[1:] / C[:-1] - 1; n = C.shape[1]; vol = np.nanstd(np.where(np.abs(rr) < .5, rr, np.nan), 0); vol = np.nan_to_num(vol, nan=.02); live = base.sum(0) > 60
    ix = np.flatnonzero(live)[np.argsort(vol[live])]; rng = np.random.default_rng(int(sys.argv[2])); out = []; kw = dict(ns=(3, 5), ss=(5,), only_u=(0,), wts=(0, 1))
    for z in range(int(sys.argv[3])):
        like = z % 2 == 0; m = np.arange(n); B = 25 if like else len(ix)
        for a in range(0, len(ix), B): h = ix[a:a + B]; m[h] = rng.permutation(h)
        r = chain(run(p, f={k: v[:, m] for k, v in f.items()}, **kw)[0], d)[1]; s = show(("shuffled among like swings" if like else "shuffled among all"), r); out.append((like, s["cagr"], s["sharpe"], alpha(r - bil[i0:], QK - bil[i0:])[1]))
    out = np.array(out, float)
    for like in (1, 0): x = out[out[:, 0] == like]; print("like swings" if like else "all", len(x), "mean cagr %.1f best %.1f, mean sharpe %.2f best %.2f, best t %.2f" % (x[:, 1].mean(), x[:, 1].max(), x[:, 2].mean(), x[:, 2].max(), x[:, 3].max()))
