"""One shared crypto account. Every book hands over its trades (share of its own equity, at the 4-hour step they happen); the account trades only the sum.

The account's return = the books' own saved returns (after their own costs) + the costs they no longer pay one by one - the cost of the summed trades - what a not-yet-traded rest would have earned.
Both sides of the saving use the same price list: 0.05% fee a side, plus 0.02% slippage on the five majors and 0.10% on the rest."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; D = ME / "data"; R = ME.parents[1]
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
TB = {"flow_v2": "round19/flowbook/returns_flow_v2.csv", "flow_machine": "round19/flowbook/returns_flow_machine.csv", "ml_book": "round19/ml_crypto/returns_ml_chooser_gross1.csv", "picker": "round19/ml_crypto/returns_ml_picker_chooser_gross1.csv", "miner": "round20/review_alpha_miner/returns_miner_all_corrected.csv"}
EB = ["rotation", "rotation_trend", "bounce", "listing", "unlock", "venue", "lean", "team"]
PERP = ["flow_v2", "flow_machine", "ml_book", "picker", "miner", "bounce", "listing", "unlock", "venue", "lean", "team"]      # all on perps already
z = np.load(D / "g4.npz", allow_pickle=True); SY = [str(s) for s in z["syms"]]; T0 = pd.Timestamp("2022-01-01"); a0 = int((T0 - pd.Timestamp("2020-01-01")) / pd.Timedelta(hours=4))
RET, FUND, LIVE = z["ret"][a0:].astype(np.float64), z["fund"][a0:].astype(np.float64), z["live"][a0:]; T, N = RET.shape
IX = pd.date_range(T0, periods=T, freq="4h"); DAYS = IX[::6]; ND = len(DAYS); J = {s: j for j, s in enumerate(SY)}
SIDE = np.array([7e-4 if s in MAJ else 1.5e-3 for s in SY]); NET = RET - FUND

def ret(b):
    r = pd.read_csv(R / TB[b] if b in TB else D / f"R_{b}.csv", index_col=0, parse_dates=True).iloc[:, 0]; r.index = r.index.tz_localize(None) if r.index.tz else r.index; return r.reindex(DAYS)
def trades(b):
    """Dense 4-hour matrix of one book's trades, share of its own equity. Coins without a Binance perp are left out of the netting (they keep their own cost)."""
    Q = np.zeros((T, N), np.float32); lost = 0.
    if b in TB:
        W = pd.read_parquet(D / f"T_{b}.parquet"); W.index = W.index + pd.Timedelta(days=1); W = W.reindex(DAYS).fillna(0); jj = [J[c] for c in W]; W = W.to_numpy(float)
        g = (1 + NET[:, jj]).reshape(ND, 6, -1).prod(1) - 1; r = (1 + RET[:, jj]).reshape(ND, 6, -1).prod(1) - 1; p = (W * g).sum(1); prev = np.vstack([np.zeros(W.shape[1]), W[:-1] * (1 + r[:-1]) / (1 + p[:-1])[:, None]])
        Q[np.ix_(np.arange(0, T, 6), jj)] = W - prev
    else:
        e = pd.read_parquet(D / f"E_{b}.parquet"); t = ((e.ts - T0).dt.total_seconds() // 14400).to_numpy().astype(int); j = e.sym.map(J); ok = j.notna().to_numpy() & (t >= 0) & (t < T); lost = float(e.dw.abs()[~j.notna()].sum() / e.dw.abs().sum())
        np.add.at(Q, (t[ok], j[ok].astype(int)), e.dw.to_numpy(np.float32)[ok])
    return Q, lost
def positions(Q):
    """Holdings of a book after each step's trades (share of its equity, coins drift, equity grows."""
    h = np.zeros(N); H = np.zeros((T, N), np.float32)
    for t in range(T): h = np.where(LIVE[t], h + Q[t], 0); H[t] = h; h = h * (1 + RET[t]) / (1 + h @ NET[t])
    return H
M4 = None
def maker():
    global M4
    if M4 is None: q = np.load(D / "maker4.npz"); M4 = {k: q[k] for k in q.files}
    return M4

def shared(Q, band=0., to="full", frac=1., every=1, off=0, how="take", patience=0, k=1., slots=None):
    """Trade the summed list Q. A rest is carried as 'not yet done' and priced at what it would have earned. band: trade a coin only when its rest is larger than this share of the account;
    to='edge' stops at the band. frac: share of the rest done each time. every/off: trade only at 4-hour steps with step % every == off. how: 'take' = market order at the step's open,
    'rest' = resting order for 4 hours, then market; 'patient' = resting order again and again, market after `patience` steps. Returns cost a day, tracking loss a day, turnover a day."""
    rest = np.zeros(N); cost, slip, turn = np.zeros(T), np.zeros(T), np.zeros(T); age = np.zeros(N); X = maker() if how != "take" else None
    for t in range(T):
        rest = rest + Q[t]; dead = ~LIVE[t]
        if dead.any(): cost[t] += k * (np.abs(rest[dead]) * SIDE[dead]).sum(); rest[dead] = 0
        if t % every == off % every:
            go = np.abs(rest) > band if band else rest != 0; q = np.where(go, rest - (np.sign(rest) * band if to == "edge" and band else 0), 0) * frac
            if how == "take": done = q; cost[t] += k * np.abs(q) @ SIDE
            else:
                f = np.where(q > 0, X["fb"][t], X["fs"][t]); known = np.isfinite(f); f = f == 1; ps, en = np.nan_to_num(X["post"][t]), np.nan_to_num(X["end"][t]); sg = np.sign(q)
                hit = known & f; late = age >= patience if how == "patient" else np.ones(N, bool); cross = ~hit & (late | ~known); done = np.where(hit | cross, q, 0)
                cost[t] += (np.abs(q) * np.where(hit, sg * ps + k * 2e-4, np.where(cross, np.where(known, sg * en, 0) + k * SIDE, 0))).sum(); age = np.where((q != 0) & ~hit & ~cross, age + 1, 0)
            rest = rest - done; turn[t] = np.abs(done).sum()
        slip[t] = rest @ NET[t]; rest = rest * (1 + RET[t])
    d = lambda x: pd.Series(x.reshape(ND, 6).sum(1), DAYS); return d(cost), d(slip), d(turn)  # noqa: E731
def shared2(U, P, band=0., to="full", frac=1., days=1, off=0, how="take", k=1., scale=None):
    """As shared(), with two lists. U: urgent trades (stops, listings, news), at the market at once. P: daily rebalancing, which may wait: done every `days` days at 4-hour step `off`, a share `frac` of the rest,
    only when the rest is over `band`, how = take or rest (resting order for 4 hours, then market). An urgent trade first cancels against the waiting rest."""
    rest = np.zeros(N); cost, slip, turn = np.zeros(T), np.zeros(T), np.zeros(T); X = maker() if how == "rest" else None
    for t in range(T):
        rest = rest + P[t]; u = U[t]; dead = ~LIVE[t]
        if dead.any(): cost[t] += k * ((np.abs(rest[dead]) + np.abs(u[dead])) * SIDE[dead]).sum(); rest[dead] = 0; u = np.where(dead, 0, u)
        x = np.where(rest * u < 0, np.sign(u) * np.minimum(np.abs(u), np.abs(rest)), 0); rest = rest + x; u = u - x; cost[t] += k * np.abs(u) @ SIDE; turn[t] = np.abs(u).sum()
        if t % 6 == off and (t // 6) % days == 0:
            q = np.where(np.abs(rest) > band, rest - (np.sign(rest) * band if to == "edge" else 0), 0) * frac
            if how == "take": cost[t] += k * np.abs(q) @ SIDE
            else:
                f = np.where(q > 0, X["fb"][t], X["fs"][t]); kn = np.isfinite(f); hit = f == 1; sg = np.sign(q); ps, en = np.nan_to_num(X["post"][t]), np.nan_to_num(X["end"][t]); cost[t] += (np.abs(q) * np.where(hit, sg * ps + k * 2e-4, np.where(kn, sg * en, 0) + k * SIDE)).sum()
            rest = rest - q; turn[t] += np.abs(q).sum()
        slip[t] = rest @ NET[t]; rest = rest * (1 + RET[t])
    d = lambda x: pd.Series(x.reshape(ND, 6).sum(1), DAYS); return d(cost), d(slip), d(turn)  # noqa: E731
def stat(x):
    x = x.dropna(); e = (1 + x).cumprod(); return dict(cagr=100 * (e.iloc[-1] ** (365 / len(x)) - 1), sr=x.mean() / x.std() * 365 ** .5, dd=100 * (1 - e / e.cummax().clip(lower=1)).max(), vol=100 * x.std() * 365 ** .5)
def yrs(x): return " ".join(f"{y % 100}:{100 * v:+.1f}" for y, v in ((1 + x.dropna()).groupby(x.dropna().index.year).prod() - 1).items())
def line(nm, x): s = stat(x); print(f"{nm:44} {s['cagr']:6.2f}%/yr sr {s['sr']:5.2f} dd {s['dd']:5.1f} vol {s['vol']:5.1f} | {yrs(x)}", flush=True); return s
if __name__ == "__main__":
    # self-check on made-up trades: two books that trade opposite cost nothing together, and a delayed trade costs exactly the move it missed
    q = np.zeros((T, N), np.float32); j = J["BTCUSDT"]; q[10, j] = .1; c, s, t = shared(q); assert abs(c.sum() - .1 * 7e-4) < 1e-9 and s.sum() == 0; c, s, t = shared(q, every=6, off=0); assert abs(s.sum() - .1 * (NET[10, j] + (1 + RET[10, j]) * NET[11, j])) < 1e-8; assert shared(q - q)[0].sum() == 0
    for b in TB.keys() | set(EB):
        if (b in TB or (D / f"E_{b}.parquet").exists()):
            Q, lost = trades(b); r = ret(b); y = (r.notna().sum()) / 365; H = positions(Q); own = (H * NET).sum(1).reshape(ND, 6).sum(1) - (np.abs(Q) @ SIDE).reshape(ND, 6).sum(1); own = pd.Series(own, DAYS)
            print(f"{b:15} cost {100 * (np.abs(Q) @ SIDE).sum() / y:5.2f}%/yr, not on Binance {100 * lost:4.1f}%, rebuilt from trades vs saved: corr {own.corr(r):.3f}, a year {100 * own.sum() / y:5.1f} vs {100 * r.sum() / y:5.1f}, gross {np.abs(H).sum(1).mean():.2f}, net {H.sum(1).mean():+.2f}", flush=True)
    # independent check of the shortcut: hold the band's real positions and price them directly
    Q, _ = trades("flow_v2"); c, s, _ = shared(Q, band=.002, to="edge"); H = positions(Q); full = pd.Series((H * NET).sum(1).reshape(ND, 6).sum(1), DAYS); rest = np.zeros(N); act = np.zeros(N); out = np.zeros(T)
    for t in range(T):
        act = np.where(LIVE[t], act, 0); want = H[t]; d = want - act; q = np.where(np.abs(d) > .002, d - np.sign(d) * .002, 0); act = act + q; out[t] = act @ NET[t]; act = act * (1 + RET[t])
    direct = pd.Series(out.reshape(ND, 6).sum(1), DAYS); print("band check, Flow v2: full book", round(full.sum(), 4), "| shortcut", round((full - s).sum(), 4), "| real positions", round(direct.sum(), 4), "| daily corr", round((full - s).corr(direct), 5)); assert abs((full - s).sum() - direct.sum()) < .03
