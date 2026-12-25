"""The account with every book as its own pot. Nothing is evened out for free: money moves only when a rule says so, and every move is paid.

paths()  three-year paths of the six books, drawn as in round 22 (joint blocks of 42 days from 2016-26, planned means with their own uncertainty, crash days, failing exchanges)
hist()   the real days 2022 to November 2026 with each January's weights
run()    one rule on many paths at once
"""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; DT = H / "data"
B6 = ["flowc", "lean_two", "vote_new1", "three_new", "engineA", "fresh_d"]; CR = np.array([1, 1, 0, 0, 0, 0], bool); PLACE = np.array([0, 0, 1, 1, 2, 2]); CASH = .04
DEEP = np.array([.27, .253, 0, 0, 0, 0]); GROSS = np.array([1.5, .9, 1, 1, 1, 1])
# cost of moving one dollar of a pot in or out: resizing its positions (coins 0.05% fee + 0.05% slip on the gross per 1x, IDX half invested at 0.4% a side, US 0.05% funds, 0.2% small companies with the short)
TRADE = np.array([.0015, .0009, .0025, .0025, .0008, .0025]); MOVE = np.array([.001, .005, .001])          # MOVE: money that leaves or enters a place (crypto, rupiah, US)
W27 = np.array([.196, .154, .159, .100, .081, .309])                                                       # accounts.json at 1x; the rest (0.1%) is cash


def paths(seed, N=4000, days=1095, crash=.1, joint=.5, fail=.015, edge=None, sure=False, block=42, twin=.8):
    """X: daily book returns at 1x, N x days x 6. hit: crash day. out: days on which each of two exchanges fails. edge: factor on each book's planned gain over cash (1 plan, 0.5 half, 0 none)."""
    rng = np.random.default_rng(seed); D = pd.read_parquet(DT / "dense.parquet")[B6]; T = pd.read_parquet(DT / "plan.parquet").loc[B6]; x = D.to_numpy(np.float32); x = x - x.mean(0); n = len(x)
    c0 = np.where(CR, 0, CASH); p = T["plan"].to_numpy(); mu = p if edge is None else c0 + (p - c0) * np.asarray(edge, float)
    new = rng.random((N, days)) < 1 / block; new[:, 0] = True; s = rng.integers(0, n, (N, days)); at = np.maximum.accumulate(np.where(new, np.arange(days), 0), 1); i = ((np.take_along_axis(s, at, 1) + np.arange(days) - at) % n).astype(np.int32)
    hit = rng.random((N, days)) < crash / 365; j = i.copy(); p0 = D.index.get_loc(pd.Timestamp("2020-02-20"))
    for a, d in zip(*np.nonzero(hit & (rng.random((N, days)) < joint))): k = min(41, days - d); j[a, d:d + k] = p0 + np.arange(k)
    out = np.where(rng.random((N, 2)) < 1 - (1 - fail) ** (days / 365), rng.integers(0, days, (N, 2)), days + 1)
    C = np.where(PLACE[:, None] == PLACE, twin, .3); np.fill_diagonal(C, 1.); mm = mu + (0 if sure else 1) * (rng.standard_normal((N, 6)) @ np.linalg.cholesky(C).T) * (T["vol"] / np.sqrt(T["years"] + 2)).to_numpy()
    X = np.empty((N, days, 6), np.float32)
    for b in range(6): X[:, :, b] = x[:, b][i if CR[b] else j] + (mm[:, b] / 365)[:, None]
    return X, hit, out, mm


def hist(cost=1, end="2026-11-30", start=2022):
    R = pd.read_parquet(DT / f"R{cost}.parquet")[B6].loc[f"{start}-01-01":end]; return R.index, R.fillna(0).to_numpy(np.float32)


def run(X, w, lev, hit=None, out=None, inside=30, across=365, band=None, check=7, xband=None, idle=None, stash=0., offs=None, scale=None, fees=1., keep=False, to_edge=False, months=None, drop=None, fin=.055, lscale=None, redis=False):
    """w: target share of each pot at 1x (6, or days x 6). lev: positions per dollar in each pot. inside / across: days between evening-outs inside a place / over all pots (0 never). band: evening out only when a pot is this far off its share
    (relative, over all pots), looked at every `check` days; xband the same for places. idle: yearly interest paid on each pot. stash: part of the crypto money kept in bills outside the exchange, positions unchanged. scale(t, W, r): size of all pots, rest in bills.
    drop(t, roll, alive): pots to close for good. lscale(t, W): size of the coin positions only, no money moves. Returns daily wealth N x (days+1), and the costs paid as share of wealth a year."""
    N, days, n = X.shape; w = np.asarray(w, float); wt = (lambda t: w[t]) if w.ndim == 2 else (lambda t: w); lev = np.asarray(lev, float); idl = np.zeros(6) if idle is None else np.asarray(idle, float)
    offs = np.random.default_rng(1).integers(0, 1 << 20, N) if offs is None else offs; W = np.ones((N, days + 1)); V = np.tile(wt(0), (N, 1)); cash = 1 - V.sum(1); paid = np.zeros(N); sc = np.ones(N); alive = np.ones((N, 6)); on = 1 - stash; ls = np.ones(N)
    carry = (idl + np.where(CR, 0, -np.maximum(lev - 1, 0) * fin)) / 365; carry[CR] = (idl[CR] * on + stash * CASH) / 365; bill = CASH / 365; roll = np.ones((N, 6))
    for t in range(days):
        lv = lev * np.where(CR, ls[:, None], 1); r = X[:, t] * lv + carry
        if hit is not None and hit[:, t].any(): h = hit[:, t]; r[h] = np.where(CR, -np.minimum(lv[h] * DEEP, on), r[h])
        V *= np.maximum(1 + r, 0); cash *= 1 + bill; roll *= 1 + X[:, t]
        if out is not None:
            for k in (0, 1): f = out[:, k] == t; V[np.ix_(f, CR)] *= 1 - .5 * on
        tot = V.sum(1) + cash; W[:, t + 1] = tot
        if t == days - 1: break
        tw = wt(t + 1); tg = tw * alive; g = np.zeros(N, bool); gi = np.zeros(N, bool)
        if drop is not None: a = drop(t, roll, alive); g |= (a != alive).any(1); alive = a; tg = tw * alive
        if lscale is not None: l2 = lscale(t, W); l2 = np.where(np.abs(l2 / ls - 1) > .15, l2, ls); fee = (V * TRADE * CR * lev).sum(1) * np.abs(l2 - ls) * fees; V *= (1 - fee / np.maximum(tot, 1e-9))[:, None]; paid += fee / np.maximum(tot, 1e-9); ls = l2
        if scale is not None: s2 = scale(t, W); ch = np.abs(s2 / sc - 1) > .15; sc = np.where(ch, s2, sc); g |= ch
        if redis: tg = tg * (tw.sum() / np.maximum(tg.sum(1), 1e-9))[:, None] * (alive.any(1))[:, None]
        tg = tg * sc[:, None]; ph = t + 1 + offs
        if across: g |= ph % across == 0
        if inside: gi = ph % inside == 0
        if band is not None or xband is not None:
            look = ph % check == 0; sh = V / np.maximum(tot, 1e-9)[:, None]
            if band is not None: g |= look & (np.abs(sh / np.maximum(tg, 1e-9) - 1) * (tg > 0) > band).any(1)
            if xband is not None:
                for q in range(3): o = PLACE == q; g |= look & (np.abs(sh[:, o].sum(1) / np.maximum(tg[:, o].sum(1), 1e-9) - 1) * (tg[:, o].sum(1) > 0) > xband)
        if w.ndim == 2 and (w[t + 1] != w[t]).any(): g[:] = True
        gi &= ~g
        if not (g.any() or gi.any()): continue
        new = V.copy()
        if g.any(): new[g] = tg[g] * tot[g, None]
        if gi.any():
            for q in range(3): o = PLACE == q; m = V[gi][:, o].sum(1); z = tg[gi][:, o]; s = z.sum(1); new[np.ix_(gi, o)] = np.where(s[:, None] > 0, z / np.maximum(s, 1e-9)[:, None], 0) * m[:, None]
        d = np.abs(new - V); fee = (d * TRADE * np.where(CR, lev, 1)).sum(1) + sum(np.abs((new - V)[:, PLACE == q].sum(1)) * MOVE[q] for q in range(3)); fee *= fees; paid += fee / np.maximum(tot, 1e-9)
        cash = tot - new.sum(1); V = new * (1 - fee / np.maximum(tot, 1e-9))[:, None]; cash = cash * (1 - fee / np.maximum(tot, 1e-9))
    return W, paid / days * 365


def score(W, days=None):
    y = (W.shape[1] - 1) / 365; g = np.maximum(W[:, -1], 1e-9) ** (1 / y) - 1; dd = 1 - (W / np.maximum.accumulate(W, 1)).min(1); lg = np.log(np.maximum(W[:, -1], 1e-9)) / y
    return dict(yr=100 * np.median(g), lo=100 * np.percentile(g, 5), hi=100 * np.percentile(g, 95), log=100 * lg.mean(), dd=100 * np.median(dd), bad=100 * np.percentile(dd, 95), tail=100 * np.sort(dd)[-len(dd) // 10:].mean(), half=100 * (dd >= .5).mean(), down=100 * (W[:, -1] < 1).mean())


def L(fc, fu=1.): return np.where(CR, fc, np.where(PLACE == 2, fu, 1.))


if __name__ == "__main__":                                                                               # self-check
    X = np.zeros((2, 800, 6), np.float32); W, p = run(X, W27, L(2.), offs=np.zeros(2, int)); assert abs(W[0, -1] - (1 + .001 * ((1 + .04 / 365) ** 800 - 1))) < 1e-5 and p.max() < 1e-4
    X[:, :, 0] = .001; a, _ = run(X, W27, L(1.), inside=0, across=0); assert abs(a[0, -1] - (1 - .196 + .196 * 1.001 ** 800)) < 1e-3                       # never evened out: pots run alone
    b, pb = run(X, W27, L(1.), inside=0, across=1, fees=0); assert abs(b[0, -1] - (1 + .196 * .001) ** 800) < 1e-3; c, pc = run(X, W27, L(1.), across=1); assert pc.min() > 0 and c[0, -1] < b[0, -1]
    hit = np.zeros((2, 800), bool); hit[0, 10] = True; d, _ = run(X * 0, W27, L(2.), hit=hit, inside=0, across=0); assert abs(d[0, 12] - (1 - 2 * (.196 * .27 + .154 * .253))) < 1e-3; e, _ = run(X * 0, W27, L(2.), hit=hit, inside=0, across=0, stash=.6); assert abs(e[0, 12] - (1 - .35 * .4)) < 2e-3
    print("self-check fine")
