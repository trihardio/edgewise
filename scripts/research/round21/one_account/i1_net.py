"""IDX: nine books, one rupiah account. Long only, cash market: only a sale and a purchase of the same stock on the same morning cancel, or a rest not yet traded. Costs: 0.15% buying, 0.25% selling, one tick a side at the quoted price."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import itertools, numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; D = ME / "data"; R = ME.parents[1]; BK = [f.stem[2:] for f in sorted(D.glob("I_*.parquet"))]
z = np.load(R / "round20/review_idx_improve/data/panel.npz", allow_pickle=True); days = pd.DatetimeIndex(z["days"]); a0 = days.searchsorted(pd.Timestamp("2019-01-01")); DAYS = days[a0:]; NM = [str(n).replace("IDX:", "") for n in z["names"]]; J = {n: j for j, n in enumerate(NM)}
O, H, L, C, Q_ = (z[k][a0:].astype(float) for k in ("O", "H", "L", "C", "R")); Cf = pd.DataFrame(C).ffill().to_numpy(); live = np.isfinite(C); r = np.vstack([Cf[1:] / Cf[:-1] - 1, np.zeros(C.shape[1])]); T, N = C.shape
o = np.where(np.isfinite(O) & (O > 0), O, Cf); ro = np.vstack([o[1:] / o[:-1] - 1, np.zeros(N)]); ro = np.nan_to_num(ro, posinf=0, neginf=0)      # open to next open: what a rest misses
q = o / Cf * pd.DataFrame(Q_).ffill().to_numpy(); tick = np.select([q < 200, q < 500, q < 2000, q < 5000], [1., 2., 5., 10.], 25.); TK = np.nan_to_num(tick / q, nan=.02).clip(0, .05); CB, CS = .0015 + TK, .0025 + TK
adj = Cf / pd.DataFrame(Q_).ffill().to_numpy(); hq, lq, cq = H / adj, L / adj, C / adj
def rest_cost():
    """Resting order one tick better than the open, filled only when the day trades through it by one more tick; if not, market at the close plus a tick. Against the open, without the fee."""
    fb, fs = lq <= q - 2 * tick, hq >= q + 2 * tick; b = np.where(fb, -TK, cq / q - 1 + TK); s = np.where(fs, -TK, 1 - cq / q + TK); return np.where(np.isfinite(b), b, TK) + .0015, np.where(np.isfinite(s), s, TK) + .0025, fb, fs
def ret(b): x = pd.read_csv(D / f"IR_{b}.csv", index_col=0, parse_dates=True).iloc[:, 0]; return x.reindex(DAYS)
def trades(b):
    e = pd.read_parquet(D / f"I_{b}.parquet"); t = DAYS.searchsorted(e.day.to_numpy()); j = e.code.map(J); ok = j.notna().to_numpy() & (t < T); B, S = np.zeros((T, N)), np.zeros((T, N)); w = e.dw.to_numpy(); jj = j.fillna(0).astype(int).to_numpy()
    u = ok & (w > 0); np.add.at(B, (t[u], jj[u]), w[u]); u = ok & (w < 0); np.add.at(S, (t[u], jj[u]), -w[u]); return B, S, float(np.abs(w[~ok]).sum() / np.abs(w).sum())
def shared(Q, band=0., to="full", frac=1., acct=None, cb=CB, cs=CS, wait=0):
    """wait: hold every sale back up to this many days, in case another book wants the stock. acct: rupiah in the account, orders in whole lots of 100."""
    rest = np.zeros(N); age = np.zeros(N); c, s, tu = np.zeros(T), np.zeros(T), np.zeros(T)
    for t in range(T):
        rest = rest + Q[t]; go = live[t] & (np.abs(rest) > band); age = np.where(rest < 0, age + 1, 0)
        if wait: go &= ~((rest < 0) & (age <= wait))
        d = np.where(go, rest - (np.sign(rest) * band if to == "edge" else 0), 0) * frac
        if acct: lot = q[t] * 100 / acct; d = np.nan_to_num(np.trunc(d / lot + np.sign(d) * .5) * lot)
        c[t] = np.clip(d, 0, None) @ cb[t] + np.clip(-d, 0, None) @ cs[t]; rest = rest - d; tu[t] = np.abs(d).sum(); s[t] = rest @ ro[t]; rest = rest * (1 + ro[t])
    f = lambda x: pd.Series(x, DAYS); return f(c), f(s), f(tu)  # noqa: E731
def stat(x): x = x.dropna(); e = (1 + x).cumprod(); return dict(cagr=100 * (e.iloc[-1] ** (243 / len(x)) - 1), sr=x.mean() / x.std() * 243 ** .5, dd=100 * (1 - e / e.cummax().clip(lower=1)).max(), vol=100 * x.std() * 243 ** .5)
def yrs(x): return " ".join(f"{y % 100}:{100 * v:+.1f}" for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items())
def line(nm, x): s = stat(x); print(f"{nm:40} {s['cagr']:6.2f}%/yr sr {s['sr']:5.2f} dd {s['dd']:5.1f} | {yrs(x)}", flush=True); return s
if __name__ == "__main__":
    RT = pd.DataFrame({b: ret(b) for b in BK}); LV = RT.notna().astype(float)
    for b in BK: f = RT[b].first_valid_index(); l = RT[b].last_valid_index(); LV.loc[f:l, b] = 1.
    A = LV.div(LV.sum(axis=1).clip(lower=1), axis=0); B, S = np.zeros((T, N)), np.zeros((T, N)); sep = pd.DataFrame(0., DAYS, BK); QB = {}; Yr = lambda s: s.mean() * 24300  # noqa: E731
    for b in BK:
        x, y, lost = trades(b); QB[b] = (x - y).astype(np.float32); sep[b] = (x * CB).sum(1) + (y * CS).sum(1); a = A[b].to_numpy()[:, None]; B += a * x; S += a * y; m = RT[b].notna(); print(f"{b:16} cost {Yr(sep[b][m]):5.2f}%/yr, turnover {(x + y).sum(1)[m].mean() * 243:5.1f}, unmatched {100 * lost:.1f}%", flush=True)
    base = (RT.fillna(0) * A).sum(axis=1); sc = (sep * A).sum(axis=1); print("same-day opposite trades: share of all trading that cancels", round(200 * np.minimum(B, S).sum() / (B + S).sum(), 2), "%"); line("separate", base); print("cost one by one", round(Yr(sc), 2)); LOG, OUT = [], {"separate": base}
    def go(nm, **k):
        c, s, tu = shared(B - S, **k); x = base + sc - c - s; OUT[nm] = x; st = line(nm, x); g = x - base; LOG.append(dict(name=f"idx {nm}", **{a: round(v, 3) for a, v in st.items()}, years=yrs(x))); print(f"      cost {Yr(c):5.2f} rest not held {Yr(-s):+5.2f} saved {Yr(g):+5.2f}%/yr | {' '.join(f'{y % 100}:{100 * v:+.2f}' for y, v in g.groupby(DAYS.year).sum().items())}", flush=True)
    go("netted"); [go(f"netted, whole lots, Rp {int(a / 1e6)}m", acct=a) for a in (1e8, 9e8)]
    for b_, to in itertools.product((.0025, .005, .01, .02), ("full", "edge")): go(f"band {b_} {to}", band=b_, to=to)
    [go(f"sales wait {w} days", wait=w) for w in (1, 3, 5)]; go("half each day", frac=.5); rb, rs, fb, fs = rest_cost(); print("resting fills: buys", round(np.nanmean(fb[(B - S) > 1e-5]), 2), "sales", round(np.nanmean(fs[(B - S) < -1e-5]), 2)); go("resting one tick better, else the close", cb=rb, cs=rs); go("the close for everything", cb=cq / q - 1 + CB, cs=1 - cq / q + CS) if False else None
    print("== overlap of holdings: days two books hold the same stock"); hold = {}
    x0 = OUT["netted"]; c0 = shared(B - S)[0]
    for b in BK: Q = (B - S) - A[b].to_numpy()[:, None] * QB[b]; c, s, _ = shared(Q); add = (RT[b].fillna(0) * A[b] + sep[b] * A[b] - (c0 - c)); m = LV[b] > 0; print(f"{b:16} adds {Yr(add[m]):+5.2f}% of the account a year, own cost {Yr((sep[b] * A[b])[m]):.2f}, cost added {Yr((c0 - c)[m]):.2f}, own Sharpe {stat(RT[b])['sr']:.2f}, Sharpe of the rest {stat((RT.drop(columns=b).fillna(0) * LV.drop(columns=b).div(LV.drop(columns=b).sum(axis=1).clip(lower=1), axis=0)).sum(axis=1))['sr']:.2f} vs all {stat(base)['sr']:.2f}", flush=True)
    pd.DataFrame(OUT).to_parquet(D / "pol_idx.parquet"); pd.DataFrame(LOG).to_csv(D / "trials_idx.csv", index=False)
