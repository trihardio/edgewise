"""Can a fit of all scores (past only, refitted every January) rank better than flow+floww? Ridge on centred percentile ranks.
Targets: rank of the 7-day net return, the net return over the market cut at +-50%, and the same divided by the coin's volatility."""
import itertools

from g1_grades import table
from rank import *
from sim import book, picks

F = np.load(H / "data/fwd.npz")
S = scores("up30", "leanb", "fund7", "has_ls")
cd = close
X = {**{k: _ for k, _ in ((k, None) for k in ())}}
import rank as rk

raw = {k: rk._S[k] for k in ("flow", "floww", "tk", "oi", "ls", "carry", "lean", "pick", "pmean", "mlb", "vol30", "mqv", "age")} | {k: S[k] for k in ("up30", "leanb", "fund7")}
raw |= {"mom1": cd.pct_change(1, fill_method=None).to_numpy(), "mom7": cd.pct_change(7, fill_method=None).to_numpy(), "mom30": cd.pct_change(30, fill_method=None).to_numpy(), "hi20": (cd / cd.rolling(20).max()).to_numpy()}
U = TOP[200]
N = list(raw)
Z = np.stack([np.nan_to_num(pct(raw[k], U) - .5) for k in N], 2).astype("float32")
SETS = {"all 20": list(range(len(N))), "books only": [N.index(k) for k in ("flow", "floww", "tk", "oi", "ls", "carry", "lean", "pick", "pmean", "mlb")], "books+vol": [N.index(k) for k in ("flow", "floww", "tk", "oi", "ls", "carry", "lean", "pick", "pmean", "mlb", "vol30", "up30")]}
net = np.where(U, F["ret7"] - F["fund7"], np.nan)
ex = np.clip(net - np.nanmean(net, 1, keepdims=True), -.5, .5)
Y = {"rank": pct(net, U) - .5, "excess": ex, "over vol": ex / np.clip(raw["vol30"], .02, None)}
yr = days.year.to_numpy()
d0 = days.get_loc(pd.Timestamp("2021-08-01"))
out = {}
for (sn, ix), (yn, y), lam in itertools.product(SETS.items(), Y.items(), (.01, .1)):
    P = np.full(U.shape, np.nan, "float32")
    for a in range(2022, 2027):
        e = days.get_loc(pd.Timestamp(f"{a}-01-01"))
        t = np.isfinite(y[d0:e - 9]) & U[d0:e - 9]
        A, b = Z[d0:e - 9][t][:, ix].astype(float), y[d0:e - 9][t].astype(float)
        b = b - b.mean()
        w = np.linalg.solve(A.T @ A + lam * len(A) * np.eye(len(ix)) * A.var(0).mean(), A.T @ b)
        te = np.flatnonzero(yr == a)
        P[te] = np.where(U[te], Z[te][:, :, ix] @ w, np.nan)
        if a == 2026 and sn == "all 20" and lam == .1:
            print(yn, "weights 2026", {N[i]: round(float(v), 3) for i, v in sorted(zip(ix, w), key=lambda q: -abs(q[1]))[:9]})
    p = pct(P, U)
    out[(sn, yn, lam)] = p
    r = [st(book(picks(p, n), 7, start="2022-01-01")) for n in (5, 10, 20)]
    T, _ = table(p, 7)
    T = T.set_index(["side", "grade"])
    print(f"{sn:11s} {yn:9s} {lam:4} | " + " | ".join(f"{n}: {q['cagr']:.0f}% {q['sharpe']} dd {q['dd']:.0f}" for n, q in zip((5, 10, 20), r)), "|", list(r[1]["yr"].values()),
          "| beat median L", round(T.beat_median[("long", "A")], 1), "S", round(T.beat_median[("short", "A")], 1), "| made money L", round(T.made_money[("long", "A")], 1), "S", round(T.made_money[("short", "A")], 1),
          "| net L", round(T.avg_net[("long", "A")], 1), "S", round(T.avg_net[("short", "A")], 1), flush=True)
np.savez(H / "data/stack.npz", **{"|".join(map(str, k)): v for k, v in out.items()})
