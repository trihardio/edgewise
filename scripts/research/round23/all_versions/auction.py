"""Auction Clock: 20 best versions chosen each January (live) against all, one account (reviewer's rebuild.py account())."""
import sys
from common import *
import os
RD = RES / "round21/review_calendar_money"
sys.path.insert(0, str(RD))
import rebuild as rb          # changes the working directory to its own folder
p, r, idx, cal, au = rb.load(); rf = rb.rf_daily(idx); S = rb.signals(cal, au); n = len(idx); R, F = r.values, rf.values
V = rb.ver_ret(S[:n], R, F); m = idx.year >= 2008; I = idx[m]; G = rb.GRID
print("versions", len(G), idx[0].date(), idx[-1].date())
acc = lambda w, c=.0005, band=.05: pd.Series(rb.account(w[m], R[m], F[m], cost=c, band=band)[0], I)
out = {}
def do(name, w, k):
    a, b = acc(w), acc(w, .001); out[name] = a
    go("auction_clock", name, k, a, b); return a
P20 = rb.pick(V, rf, idx, 20)
base = do("live: best 20 each January", rb.target(S, P20, idx), 20)
for k in (1, 5, 50, 100): do(f"best {k} each January", rb.target(S, rb.pick(V, rf, idx, k), idx), k)
allw = S[:n].mean(1); A = do("all versions", allw, len(G))
for nm, f in {"k>0": lambda g: g[2] > 0, "v>0": lambda g: g[1] > 0, "k>0 v>0": lambda g: g[2] > 0 and g[1] > 0, "no refunding flag": lambda g: g[3] == 0}.items():
    c = [i for i, g in enumerate(G) if f(g)]; do(f"all with {nm} ({len(c)})", S[:n][:, c].mean(1), len(c))
rng = np.random.default_rng(1)
for k in (4, 8, 16, 32):
    q = [st(acc(S[:n][:, rng.choice(len(G), k, False)].mean(1))) for _ in range(40)]
    print(k, "random versions: a year", np.percentile([x["cagr"] for x in q], [10, 50, 90]), "sharpe", np.percentile([x["sharpe"] for x in q], [10, 50, 90]).round(2))
for sc in (abs(base).mean() / abs(A).mean(),): print("exposure ratio live/all", round(sc, 2))
g = base.std() / A.std(); L = acc(allw * g); show(f"all, scaled x{g:.2f} to the live book's swings", L, acc(allw * g, .001)); out["all scaled"] = L
print("all - live, points a year, t:", diff_t(A, base), "scaled:", diff_t(L, base))
ex = pd.DataFrame({k: v for k, v in out.items()}); ex.to_parquet(H / "data/auction.parquet")
sys.stdout.flush(); os._exit(0)
