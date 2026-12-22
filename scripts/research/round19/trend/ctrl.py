"""Is the life-high signal more than luck? Same exits and ticket size; entries (a) at random coins on the same days, (b) on breakouts that are NOT life highs."""
from lab import *
import lab, sys
kind = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 5.
M = Mkt(kind); kw = dict(N=20, k=k, top=9999, flt="ath", maxpos=400, risk=1., cap=.005, gross=2.)
x, t, g = run(M, **kw); yr = lambda t: M.idx[np.minimum(t.in_.astype(int), len(M.idx) - 1)].year  # noqa: E731
def line(n, t):
    r = t.pnl / .005 * 100; y = r.groupby(yr(t)).mean(); print(f"{n:22} n {len(t):5} mean {r.mean():+.1f} median {r.median():+.1f} wins {100*(r>0).mean():.0f}% |", " ".join(f"{str(a)[2:]}:{b:+.0f}" for a, b in y.items())); return r.mean()
real = line("life high", t); elig = ((M.age >= 30) & M.atr.notna()).to_numpy()
brk0 = M.brk; L, S = brk0(20); ath = M.feat("ath") > 0
young = (M.age <= 365).to_numpy()
def with_sig(sig, name=None):
    M.brk = lambda N: (sig, S); r = run(M, **{**kw, "flt": ""})[1]; M.brk = brk0
    return line(name, r) if name else r.pnl.mean() / .005 * 100
with_sig(L & ~ath, "breakout, not life high"); with_sig(L & ~ath & young, "same, first year only"); with_sig(L & ath & young, "life high, first year")
rng = np.random.default_rng(1); days = np.bincount(t.in_.astype(int) - 1, minlength=len(M.idx)); out = []
for j in range(200):
    sig = np.zeros(elig.shape, bool)
    for d in np.nonzero(days)[0]:
        c = np.nonzero(elig[d] & young[d])[0]
        if len(c): sig[d, rng.choice(c, min(days[d], len(c)), replace=False)] = True
    out.append(with_sig(sig))
out = np.array(out); print(f"random first-year coins, same days: mean {out.mean():+.1f}, 95th pct {np.percentile(out, 95):+.1f}, max {out.max():+.1f}; share at or above real {np.mean(out >= real):.3f}")
