"""Slow drain: coins whose exchange balances shrink over one to three months against coins piling up on exchanges. By exchange, by horizon, by year, against price, size and volume, perp shorts with funding, and a shuffle of coin names as luck."""
import sys, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import st, yr, log, ex_best
from cexlib import load, universe, clean, Px, book, IDX
L = np.log; X = load(); U = universe(X); P = Px(U); fl, ba = clean(X, U); S0 = "2023-03-01"
def sig(fl, ba): nz = lambda x: x.where(x > 0); return {**{f"share{n}": -(fl.rolling(n).sum() / nz(ba.rolling(n).mean())) for n in (20, 30, 45, 60, 90, 120)}, **{f"bal_x{n}": -L(nz(ba) / nz(ba).rolling(n, min_periods=n * 2 // 3).mean()) for n in (60, 90, 120)}}  # noqa: E731
G = sig(fl, ba); rows, R = [], {}
def leg(s, **k): a, b, w = book(s.where(ba * P.c.shift(1) > 1e6), P, **k); z = ((a + b) / 2)[S0:]; return z, a[S0:], b[S0:], w[S0:]
print("exchanges", list(X), "coins", len(U), "live", P.live.sum(axis=1).groupby(IDX.year).mean().round(0).to_dict())
for k, s in G.items():
    o = []
    for h in (7, 14, 21, 42):
        for f in (.2, 1 / 3): z, a, b, w = leg(s, hold=h, frac=f); n = f"{k}_h{h}_{f:.2f}"; R[n] = z; rows.append(dict(name=n, **st(z), note=yr(z))); o.append(st(z)["sh"])
    print(f"{k:9s} Sharpe by hold 7,14,21,42 (fifth, third):", o)
log("slow drain grid", rows); t = pd.DataFrame(rows); print("versions", len(t), "median", t.sh.median(), "positive", round((t.sh > 0).mean(), 2))
R = pd.DataFrame(R); M = R.mean(axis=1); print("all versions averaged", st(M), yr(M)); z, a, b, w = leg(G["share60"], hold=21); ew = (P.live.div(P.live.sum(axis=1), axis=0) * P.r.fillna(0)).sum(axis=1)[S0:]; print("share60 h21 third", st(z), yr(z), "| long less market", st(a - ew), "| short plus market", st(b + ew), "| 2x cost", st(leg(G["share60"], hold=21, cost=.004)[0])["cagr"], "| lag 2", st(leg(G["share60"], hold=21, lag=2)[0])["sh"], "| lag 7", st(leg(G["share60"], hold=21, lag=7)[0])["sh"], "| liq>$5M", st(leg(G["share60"], hold=21, u=P.live & (P.liq > 5e6))[0]))
zp = leg(G["share60"], hold=21, short="perp")[0][:"2026-11-29"]; print("perp shorts with funding to 29 November", st(zp), yr(zp), "| same days spot shorts", st(z[:"2026-11-29"]))
for e in X: f1, b1 = clean({e: X[e]}, U); g = sig(f1, b1); q = [st(((lambda a, b: (a + b) / 2)(*book(g[k].where(b1 * P.c.shift(1) > 5e5), P, hold=21)[:2]))[S0:]) for k in ("share30", "share60", "bal_x90")]; print(f"  only {e:12s} share30, share60, bal_x90:", [(x["sh"], x["cagr"]) for x in q])
lc = L(P.c.where(P.c > 0)); K = {"mom30": lc.diff(30).shift(1), "mom60": lc.diff(60).shift(1), "mom90": lc.diff(90).shift(1), "small": -L(P.liq), "low vol": -lc.diff().rolling(60).std().shift(1)}
for n, s in K.items(): q = leg(s, hold=21, lag=0)[0]; print("  control", n, st(q), yr(q), "corr with drain %.2f" % q.corr(z))
def fm(cols, h=21):
    y = P.r.rolling(h).sum().shift(-h + 1).where(P.live); b = []
    for d in IDX[(IDX >= S0) & (IDX <= IDX[-1] - pd.Timedelta(days=h))][::7]:
        f = pd.DataFrame({**{c: s.loc[d] for c, s in cols.items()}, "y": y.loc[d]}).dropna()
        if len(f) < 25: continue
        A = (f[list(cols)].rank(pct=True) - .5).to_numpy(); b.append(np.linalg.lstsq(np.c_[np.ones(len(f)), A], f.y.to_numpy(), rcond=None)[0][1:])
    b = np.array(b); return {c: (round(b[:, i].mean() * 1e4), round(b[:, i].mean() / b[:, i].std() * (len(b) * 7 / h) ** .5, 1)) for i, c in enumerate(cols)}
g = G["share60"].shift(1); print("21-day return, highest to lowest rank, bp (t on non-overlapping months): alone", fm({"drain": g}), "with controls", fm({"drain": g, **K}))
rng = np.random.default_rng(2); q = []; N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; base = G["share60"].where(ba * P.c.shift(1) > 1e6)
for i in range(N): p = rng.permutation(len(U)); s = pd.DataFrame(np.where(base.notna(), base.to_numpy()[:, p], np.nan), IDX, U); a, b, _ = book(s, P, hold=21); q.append(st(((a + b) / 2)[S0:])["sh"])
q = np.array(q, float); print("names shuffled", N, "mean %.2f 95th %.2f as good %.3f" % (q.mean(), np.quantile(q, .95), (q >= st(z)["sh"]).mean()))
