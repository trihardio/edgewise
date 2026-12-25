"""What pays in Flow Book v2: each fact alone, each group alone, each group left out, trend alone; price, funding and cost; Sharpe by year."""
from c import *
core, v2, P, G = flow(); di = P.idx.tz_localize(None); W0 = {}; rows = []; net, ret, fp = (np.nan_to_num(x.to_numpy()) for x in (P.net, P.ret, P.fp))
SIGN = {f: s for g in ("flowM", "carryM", "flowOI", "crowd") for f, s in core.GRP[g]}
def grid(score, sets=None):
    out = 0
    for top, wt in v2.UNI.items():
        raw = sum(core.fifths(P, score(s, top), q) for s in (sets or [None]) for q in v2.QS) / len(v2.QS) / len(sets or [1]); out = out + wt * sum(w * core.hold(raw, H) for H, w in v2.HOLDS.items())
    return out
def rep(nm, T):
    x, tu = core.pnl(P, T, parts=True); W = T.shift(1).fillna(0).to_numpy(); x.index = tu.index = di; x2 = core.pnl(P, T, 2); m = di >= "2022"; f = pd.Series(-(W * fp).sum(1), di)[m]; x = x[m]; s = st(x); c = (x2.to_numpy()[m] - x.to_numpy()); gp = x - c * -1 * 1. if False else x - c  # gross = net + cost, cost = x - x2
    price = gp - f; q26 = [sh(x["2026"][x["2026"].index.quarter == q]) for q in (1, 2, 3, 4)]
    print(f"{nm:22s} {s['cagr']:5.1f}% Sh {s['sh']:5.2f} dd {s['dd']:4.1f} | a year: price {price.mean()*36500:5.1f} fund {f.mean()*36500:5.1f} cost {c.mean()*36500:6.1f} | Sh {yrs(x, 's')} | 26 Q {' '.join(f'{q:.1f}' for q in q26)}", flush=True); rows.append(["autopsy", nm, round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), yrs(x, "s")]); X[nm] = x; F[nm] = f; return x
X, F = {}, {}; SG = lambda *g: (lambda s, top: G(list(g), top)); mem = {}
def setsum(sets): return lambda s, top: G(s, top)
Tv = grid(setsum(0), list(v2.SETS.values())); TR = pd.read_parquet(RS / "round19/flowbook/data/T_trend.parquet"); rep("v2 grid", Tv); rep("trend", TR); rep("v2+trend, no vt", Tv + TR); full = core.vol_target(P, Tv + TR); rep("v2+trend, vt", full)
np.savez_compressed(D / "flow_parts.npz", v2=Tv.to_numpy(np.float32), trend=TR.to_numpy(np.float32), full=full.to_numpy(np.float32))
for g in ("flow7", "flowM", "carry3", "carryM", "flowOI", "crowd", "retail"): rep("group " + g, grid(SG(g)))
FM = {"flow": {"flow7", "flowM"}, "carry": {"carry3", "carryM"}, "flowOI": {"flowOI"}, "crowd": {"crowd"}}
for k, dr in FM.items(): rep("v2 without " + k, grid(setsum(0), [t for s in v2.SETS.values() if (t := [g for g in s if g not in dr])]))
for f, sg in SIGN.items(): core.GRP["_" + f] = [(f, sg)]; rep("fact " + f, grid(SG("_" + f)))
pd.DataFrame(X).to_parquet(D / "a1.parquet"); log(rows)
