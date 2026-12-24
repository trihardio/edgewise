"""Discount Snapback decided on old NAVs: what does it cost?  Ridge forecasts fitted walk-forward on clean NAVs (the live model's inputs), then the
same rule with a share of the funds showing yesterday's NAV on the evening of the decision, as the live book meets them.  Trades at the next close, costs as live."""
import env, json
import numpy as np, pandas as pd
from lemma.forwardtest import us_discount as ud
D = env.ROOT / "scripts/research/round19/wildcard/data"
funds = json.loads(ud.FUNDS.read_text())
def read(sub, name):
    d = pd.read_parquet(D / sub / f"{name}.parquet")
    d = d[~d.index.duplicated()].rename(columns={"adj": "adj close"}); d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    return d.loc["2008":]
P = {s: read("cef", s) for s in funds if (D / "cef" / f"{s}.parquet").exists() and (D / "cefnav" / f"X{s}X.parquet").exists()}
x = ud.panel(P, {s: read("cefnav", f"X{s}X") for s in P}); del P
print("days, funds", x["C"].shape)
c, a, n, na = x["C"], x["A"], x["N"].ffill(limit=5), x["NA"].ffill(limit=5)
q = c / n - 1; jump = (np.log(n).diff() - np.log(c).diff()).abs() > 0.25
q = q.where(q.abs() < 0.45).mask(jump.rolling(250, min_periods=1).max() > 0)
r = a.pct_change(fill_method=None).clip(-0.4, 0.4); usd = (c * x["V"]).rolling(60, min_periods=30).median()
ok = (usd > 5e5) & q.notna() & (q.rolling(250, min_periods=120).count() >= 120)
nr = na.pct_change(fill_method=None).clip(-0.2, 0.2)

def roll(old, new, k, m):
    """Rolling mean and deviation with only today's value replaced."""
    w = old.rolling(k, min_periods=m); N, s1, s2 = w.count(), w.mean(), w.std()
    if new is old: return s1, s2
    S, Q = s1 * N - old + new, s2 ** 2 * (N - 1) + N * s1 ** 2 - old ** 2 + new ** 2
    return S / N, np.sqrt(((Q - S ** 2 / N) / (N - 1)).clip(lower=1e-12))
rq0 = q - ud.peers(q, nr)

def inputs(mask=None):
    if mask is None: qs, nas, rqs = q, na, rq0
    else:
        qs = q.where(~mask, c / n.shift(1) - 1).where(q.notna()); qs = qs.where(qs.abs() < .45, q)
        nas = na.where(~mask, na.shift(1)); rqs = qs - ud.peers(qs, nr)
    f = {}
    for k in (60, 250):
        m, s = roll(q, qs, k, int(k * .6)); f[f"z{k}"] = -(qs - m) / s
    f |= {"dev60": roll(q, qs, 60, 40)[0] - qs, "dev250": roll(q, qs, 250, 150)[0] - qs, "disc": -qs, "chg1": q.shift(1) - qs, "chg5": q.shift(5) - qs,
          "rev5": -a.pct_change(5, fill_method=None), "navmom": nas / na.shift(60) - 1}
    f |= {f"pdev{k}": roll(rq0, rqs, k, m)[0] - rqs for k, m in ((20, 12), (60, 36), (250, 150))}
    f |= {"plev": -rqs, "nav5": nas / na.shift(5) - 1, "vsp": np.log((c * x["V"]).rolling(5).mean() / usd), "vol": r.rolling(60).std(),
          "off_high": a / a.rolling(250, min_periods=120).max() - 1}
    f["dec_high"] = f["off_high"].mul(c.index.month == 12, axis=0)
    f = {k: v.where(ok) for k, v in f.items()}; good = f["dev60"].notna().to_numpy(); o = {}
    for k in f: o[f"r_{k}"] = (f[k].rank(axis=1, pct=True) - .5).to_numpy("float32")[good]
    for k in ud.RAW: o[f"x_{k}"] = f[k].sub(f[k].mean(axis=1), axis=0).clip(-.15, .15).to_numpy("float32")[good]
    return np.nan_to_num(np.column_stack([o[k] for k in NAMES])), good
NAMES = [str(k) for k in ud.model()["facts"]]
X, good = inputs(); T = c.index; ii, jj = np.nonzero(good)
for d, want in ud.facts(x, [T[-1], T[-300]]).items():
    i = T.get_loc(d); mine = pd.DataFrame(X[ii == i], c.columns[good[i]], NAMES)
    gap = (mine - want[NAMES].reindex(mine.index)).abs().max().max(); print("largest difference to the live module's inputs on", d.date(), round(float(gap), 6)); assert gap < 5e-3
A = a.ffill(); W = {}
for H in (5, 10):
    fut = (A.shift(-1 - H) / A.shift(-1) - 1).clip(-.3, .3); ex = fut.sub(fut.where(ok).mean(axis=1), axis=0).to_numpy()[ii, jj]
    for y in range(2014, 2027):
        first = T.searchsorted(pd.Timestamp(y, 1, 1)); tr = (ii + 1 + H < first) & np.isfinite(ex)
        B = X[tr].astype("float64"); mu, sd = B.mean(0), B.std(0) + 1e-9; Z = (B - mu) / sd; t = ex[tr]
        W[H, y] = mu, sd, np.linalg.solve(Z.T @ Z + .1 * len(Z) * np.eye(Z.shape[1]), Z.T @ (t - t.mean()))

def score(Y):
    yr = T.year.to_numpy()[ii]; out = np.zeros(len(ii))
    for y in range(2014, 2027):
        m = yr == y
        for H in (5, 10): mu, sd, w = W[H, y]; out[m] += ((Y[m] - mu) / sd) @ w / 2
    S = np.full(c.shape, np.nan); S[ii, jj] = out * 1.2; return S
R = np.nan_to_num(a.pct_change(fill_method=None).to_numpy()); C = .0005 + ud.spreads(x).fillna(.004).to_numpy() / 2

def run(S, lag=1):
    k0 = T.searchsorted(pd.Timestamp("2014-01-01")) + 2; val = np.zeros(c.shape[1]); cash, out, swaps = 1.0, [], 0
    for t in range(k0, len(T)):
        v0 = cash + val.sum(); val *= 1 + R[t]; f = np.where(np.isfinite(S[t - lag]), S[t - lag], -9.); held, k = val > 0, C[t - lag]
        best = np.argsort(-(f + ud.LAM * k * np.where(held, 1, -1)))[:ud.K]; want = np.zeros(len(f), bool); want[best[f[best] > -9]] = True
        go, new = held & ~want, want & ~held
        if new.any() or go.any():
            cash += (val[go] * (1 - k[go])).sum(); val[go] = 0
            if new.any(): val[new] = cash / new.sum() * (1 - k[new]); cash = 0.0
            swaps += int(new.sum())
        out.append((cash + val.sum()) / v0 - 1)
    s = pd.Series(out, T[k0:]); s.attrs["swaps"] = swaps; return s

def yearly(s): return ((1 + s).prod() ** (252 / len(s)) - 1) * 100
def show(name, ss):
    g = [yearly(s) for s in ss]; print(f"{name:56} {np.mean(g):6.1f}% a year ({min(g):.1f} to {max(g):.1f}), Sharpe {np.mean([s.mean() / s.std() * 252 ** .5 for s in ss]):.2f}, since 2021 "
        f"{np.mean([yearly(s['2021':]) for s in ss]):5.1f}%, swaps {np.mean([s.attrs['swaps'] for s in ss]):.0f}", flush=True)
base = run(score(X)); show("all NAVs in", [base]); show("all NAVs in, traded one session later", [run(score(X), 2)])
print("NAVs that repeat by themselves:", round(float(((n == n.shift(1)) & ok).sum().sum() / ok.sum().sum()), 3))
g = np.random.default_rng(5); keep = {"base": base}
for p, runs in ((.1, 3), (.2, 3), (.4, 3), (.9, 1)):
    ss = [run(score(inputs(pd.DataFrame(g.random(c.shape) < p, T, c.columns))[0])) for _ in range(runs)]
    show(f"{p:.0%} show yesterday's NAV, other funds each day", ss); keep[f"any{p}"] = ss[0]
for p in (.2, .4):
    ss = [run(score(inputs(pd.DataFrame(np.tile(g.random(c.shape[1]) < p, (len(T), 1)), T, c.columns))[0])) for _ in range(3)]
    show(f"{p:.0%} show yesterday's NAV, always the same funds", ss)
pd.DataFrame(keep).to_csv(env.HERE / "data/stale_nav.csv")
