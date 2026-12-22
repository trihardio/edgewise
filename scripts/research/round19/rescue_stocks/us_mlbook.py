"""Walk-forward ML scores as a long-only large-cap book: every day a tenth of the money goes into the top N for 10 sessions (open t+1), 5 bps a side."""
from us_feat import *
import statsmodels.api as sm
Z = setup(); P = np.load(D / "us_pred.npy"); C = pd.DataFrame(Z["C"]).ffill(limit=250).to_numpy("float32"); O = np.where(np.isfinite(Z["O"]), Z["O"], C); n = len(C); dt = Z["dt"]; sy = list(Z["sym"]); s = sy.index("SPY"); r = np.nan_to_num(C / lag(C) - 1)
oc = C / O - 1
def book(mask, N, H=10, side=1, cost=.0005, S=P):
    x = np.where(mask & np.isfinite(S), side * S, -np.inf); k = np.argpartition(-x, N, 1)[:, :N]; out = np.zeros(n); a = dt.searchsorted(pd.Timestamp("2012-01-03"))
    for t in range(a, n - 1):
        j = k[t]; v = np.ones(N); prev = 1.
        for h in range(1, H + 1):
            if t + h >= n: break
            v = v * (1 + (oc[t + 1, j] if h == 1 else r[t + h, j])); m = v.mean(); out[t + h] += (m / prev - 1 - cost * ((h == 1) + (h == H))) / H; prev = m
    return pd.Series(out, dt)[a + 1:]
def st(r): e = (1 + r).cumprod(); return f"{100 * (e.iloc[-1] ** (252 / len(r)) - 1):5.1f}% sh {r.mean() / r.std() * 252 ** .5:.2f} dd {100 * (1 - e / e.cummax()).max():.0f}"
yr = lambda r: " ".join(f"{str(y)[2:]}:{100 * ((1 + g).prod() - 1):.0f}" for y, g in r.groupby(r.index.year))
spy = pd.Series(r[:, s], dt)["2012-01-04":]; qqq = pd.Series(r[:, sy.index("QQQ")], dt)["2012-01-04":]; print("SPY", st(spy), yr(spy)); print("QQQ", st(qqq), yr(qqq)); rng = np.random.default_rng(0); keep = {}
for nm, mask in (("big", Z["big"]), ("ndx", Z["ndx"]), ("all", Z["U"])):
    for N in (10, 20, 50):
        b = book(mask, N); keep[f"{nm}{N}"] = b; b = b[b != 0] if nm == "ndx" else b; m = sm.OLS(b, sm.add_constant(pd.concat([spy, qqq], axis=1).reindex(b.index))).fit(); print(nm, N, st(b), f"alpha/yr {100 * 252 * m.params.iloc[0]:.1f} t {m.tvalues.iloc[0]:.1f} beta {m.params.iloc[1:].sum():.2f} |", yr(b))
b = book(Z["big"], 20, S=rng.random(P.shape)); m = sm.OLS(b, sm.add_constant(pd.concat([spy, qqq], axis=1))).fit(); print("random big 20", st(b), f"alpha {100 * 252 * m.params.iloc[0]:.1f} t {m.tvalues.iloc[0]:.1f}")
pd.DataFrame(keep).to_parquet(D / "us_mlbook.parquet")
