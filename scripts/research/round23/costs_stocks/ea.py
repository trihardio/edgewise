"""Leveraged Engine A: units left alone between signals, wider step, trading to the edge. The lab's January choice of versions stays. Real funds, next open, 5 bps a side (10 at double costs)."""
import sys, pathlib, pickle, warnings; warnings.filterwarnings("ignore")
MY = pathlib.Path(__file__).resolve().parent; LB = MY.parents[1] / "round19/us_leverage"; sys.path.insert(0, str(LB)); sys.dont_write_bytecode = True
import final as Z
from final import *
wA, rA, pA = chainA(fam); print("live form", st(rA, "2004"))
E0 = sum(fam[k] for k in ("dm", "dip")) / 2; raw = {}
for n in set(pA.values()): c, k, tv = n.split("|"); raw[n] = ens.cap_book(sum(fam[q] for q in c.split("+")) / len(c.split("+")), float(k) if "." in k else int(k), float(tv), step=0.)
w0 = pd.concat([raw[pA[2004]].loc[:"2003"]] + [raw[n].loc[str(y)] for y, n in pA.items()]); i = w0.index; cols = list(w0.columns); a = lib.ON[cols].reindex(i).fillna(0).to_numpy(); b = lib.ID[cols].reindex(i).fillna(0).to_numpy(); c = lib.R["cash"].reindex(i).fillna(0).to_numpy(); X, S = w0.to_numpy(), wA.reindex(i)[cols].to_numpy(); lev = np.array([3, 3, 3, 3, 2.])
def sim(mode, band=.2, edge=0., fee=.0005):
    """mode snap: the live targets (exposure steps of 0.2); daily: brought back to them every day, as in the lab's test; else only when the target moves. raw: unstepped targets, trade when the holding is off by band/leverage"""
    w = np.zeros(5); r = np.zeros(len(i)); tu = np.zeros(len(i)); bd = band / lev; lt = np.zeros(5)
    for t in range(1, len(i)):
        g = w @ a[t] + (1 - w.sum()) * c[t]; d = w * (1 + a[t]) / (1 + g)
        if mode == "daily": n = S[t - 1].copy()
        elif mode == "steps": n = np.where(S[t - 1] != lt, S[t - 1], d); lt = S[t - 1].copy()
        else: q = X[t - 1]; off = q - d; n = np.where((np.abs(off) > bd) | ((q == 0) & (d > 0)), np.where((q > 0), q - np.sign(off) * edge * bd, q), d); n = np.maximum(n, 0)
        if n.sum() > 1: n = n / n.sum()
        x = np.abs(n - d).sum(); g2 = n @ b[t]; r[t] = (1 + g) * (1 - fee * x) * (1 + g2) - 1; tu[t] = x; w = n * (1 + b[t]) / (1 + g2)
    return pd.Series(r, i), pd.Series(tu, i)
base = {}; o = {}; n_ = 0
def rep(nm, r, r2, tu):
    z, z2 = st(r, "2004"), st(r2, "2004"); d = (r - base[1])["2004":]; d2 = (r2 - base[2])["2004":]; yb = int((d.groupby(d.index.year).sum() > 0).sum()); e = r["2004":] / r["2004":].std() - base[1]["2004":] / base[1]["2004":].std(); print(f"{nm:34s} {z['cagr']} Sh {z['sh']} DD {z['dd']} t/o {tu['2004':].mean() * 252:.0f} cost {tu['2004':].mean() * 252 * .05:.2f} | {25200 * d.mean():+.2f} a year t {d.mean() / d.std() * len(d) ** .5:.1f} better {yb}/23, equal risk t {e.mean() / e.std() * len(e) ** .5:.1f} | 2x {z2['cagr']} Sh {z2['sh']} {25200 * d2.mean():+.2f} t {d2.mean() / d2.std() * len(d2) ** .5:.1f}", flush=True)
for nm, kw in (("live: steps, daily reset", dict(mode="daily")), ("steps, units left alone", dict(mode="steps")), *((f"raw, band {b_} to {'edge' if e_ else 'target'}", dict(mode="raw", band=b_, edge=e_)) for b_ in (.2, .3, .4, .6, .8) for e_ in (0., 1.))):
    r, tu = sim(**kw); r2, _ = sim(fee=.001, **kw)
    if not base: base = {1: r, 2: r2}; print("equal to the lab's run:", float((r - rA.reindex(i))["2004":].abs().max()))
    rep(nm, r, r2, tu); o[nm + "|1"] = r; o[nm + "|2"] = r2; n_ += 1
pd.DataFrame(o).to_parquet(MY / "data/ea.parquet")
with open(MY / "trials.csv", "a") as f_: f_.write(f"ea,{n_},\"Engine A: band, edge, drift\"\n")
