"""Can noise that has nothing to do with the signal be taken out, so that death shows sooner? Seven plain coin bets (market, moves, swings, size, funding, reversal, new coins) as controls; betas of the last 180 days, known the day before."""
from c import *
sys.path.insert(0, str(RS / "round19/flowbook")); import december as DEC, core
P = DEC.PX(); di = P.idx.tz_localize(None); U = P.uni(100); lc = np.log(P.c); one = lambda S: core.pnl(P, core.fifths(P, S.where(U), .3), 0)          # before costs: a control, not a trade
F = pd.DataFrame({"market": (P.net.where(U.shift(1).fillna(False)).mean(axis=1)), "mom30": one(lc - lc.shift(30)), "mom7": one(lc - lc.shift(7)), "rev1": one(lc - lc.shift(1)), "vol": one(P.vol), "size": one(P.med), "fund": one(P.fund.rolling(7, min_periods=3).mean()), "age": one(P.age), "taker_day": one(P.taker)}); F.index = di; F.to_parquet(D / "factors.parquet")
z = np.load(D / "e1.npz", allow_pickle=True); C = list(z["cols"]); real = pd.Series(z["real"][:, 0], di); zi = pd.Series(z["real"][:, 7], di)
def resid(y, X, L=180, ridge=5.):
    X = X.fillna(0).to_numpy(); y = y.to_numpy(); o = np.full(len(y), np.nan)
    for t in range(L, len(y)):
        A = X[t - L:t]; m = A.mean(0); s = A.std(0) + 1e-9; B = (A - m) / s; b = np.linalg.solve(B.T @ B + ridge * np.eye(B.shape[1]), B.T @ (y[t - L:t] - y[t - L:t].mean())); o[t] = y[t] - (X[t] - 0 * m) / s @ b
    return pd.Series(o, di)
for nm, cs in {"none": [], "market": ["market"], "market mom vol size": ["market", "mom30", "mom7", "vol", "size"], "all but funding, taker": ["market", "mom30", "mom7", "rev1", "vol", "size", "age"], "all but taker": ["market", "mom30", "mom7", "rev1", "vol", "size", "age", "fund"]}.items():
    g = lambda y: (resid(y, F[cs]) if cs else y)["2022":]; r = g(real); dd = [g(pd.Series(z[f"dead{k}"][:, 0], di)) for k in range(0, 24, 3)]; m0 = np.mean([d.mean() for d in dd])
    print(f"{nm:26s} swing {r.std()*1910.5:5.1f}% mean {r.mean()*36500:5.1f} | dead mean {m0*36500:5.1f} | distance {(r.mean()-m0)/r.std()*365**.5:.2f} | dead spread of yearly t {np.std([sh(d) for d in dd]):.2f}", flush=True); log([["controls", nm, round((r.mean()-m0)/r.std()*365**.5, 2), "distance alive to dead a year"]])
