"""Flow Machine: the layer picked each January (live) against all four layers in one account; then also all five fact rules. Lab's panel and pnl()."""
import sys, os
from common import *
FB = RES / "round19/flowbook"; os.chdir(FB); sys.path.insert(0, str(FB))
import csv as _c
from core import *
import core
P = Panel(); L = lambda k: pd.read_parquet(FB / f"data/T_{k}.parquet").astype(float); Q = L("trend"); f = lambda X: band(P, vol_target(P, X), .002)
LAY = {"none": lambda X: X, "trend": lambda X: X + Q, "vt": f, "trend+vt": lambda X: f(X + Q)}
live_ = pd.read_parquet(FB / "data/base_T.parquet").astype(float); HH = {k: pnl(P, fn(live_)) for k, fn in LAY.items()}; sh = lambda x: x.mean() / x.std()
ch = {y: max(HH, key=lambda k: sh(HH[k]["2020-09":f"{y - 1}-12-31"])) for y in range(2022, 2027)}; print("layer picked", ch, "data", P.idx[0].date(), P.idx[-1].date(), flush=True)
import common
H = common.H; out = {}
def do(nm, W, k):
    a, tu = pnl(P, W, parts=True); b = pnl(P, W, 2.); a, b = a["2022":], b["2022":]; out[nm] = a; gr = W.abs().sum(axis=1)["2022":].mean()
    go("flow_machine", nm + f" [gross {gr:.1f}, turn {tu['2022':].mean():.2f}]", k, a, b); return a
def chained(D, key): 
    i = lambda y: P.idx.searchsorted(pd.Timestamp(f"{y}-01-01", tz="UTC")) - 1
    return pd.concat([D[key[y]].iloc[i(y):i(y + 1) if y < 2026 else None] for y in key]).reindex(P.idx).fillna(0)
X = L("blind_t2"); D = {k: fn(X) for k, fn in LAY.items()}
base = do("layer picked each January (live)", chained(D, ch), 1)
def cmp(r):
    print("   minus live, t:", *map(float, diff_t(r, base)), "| at equal swings", *map(float, diff_t(r * float(base.std() / r.std()), base)), flush=True)
for k in LAY: do("always " + k, D[k], 1)
cmp(do("all 4 layers", sum(D.values()) / 4, 4))
cmp(do("2 layers with the trend book", (D["trend"] + D["trend+vt"]) / 2, 2))
cmp(do("2: none and trend+vt", (D["none"] + D["trend+vt"]) / 2, 2))
SETS_ = [k for k in ("blind_t1.5", "blind_t2", "blind_top10", "blind_top20", "blind_allsigns")]
A = 0
for s in SETS_:
    Y = L(s); show(f"   {s} alone, trend on top", pnl(P, Y + Q)["2022":]); A = A + Y / len(SETS_)
E = {k: fn(A) for k, fn in LAY.items()}
cmp(do("5 fact rules, layer picked", chained(E, ch), 5)); cmp(do("5 fact rules x 4 layers", sum(E.values()) / 4, 20))
b2 = band(P, sum(D.values()) / 4, .001); cmp(do("all 4 layers, trades under 0.1% left out", b2, 4))
pd.DataFrame(out).to_parquet(H / "data/flow.parquet")
