"""Own rebuild of the Report Vote Book from its description: yearly ridge scores, 324 paper rules, 30 best by past Sharpe, one account."""
import json, sys, itertools, numpy as np, pandas as pd
W = __import__("pathlib").Path(__file__).resolve().parent
z = np.load(W / "data/px.npz"); IX = pd.DatetimeIndex(z["idx"]); O, C, R, HH, V, TK, TR = (z[k] for k in ("O", "C", "R", "hh", "v20", "tick", "tr")); ARA, NS, EW = z["ara"], z["nosell"], z["ew"]; COLS = z["cols"]
NOBUY = ARA | ~TR | ~(O > 0); NOSELL = NS | ~TR | ~(O > 0); C = np.nan_to_num(C); O = np.nan_to_num(O); TK = np.nan_to_num(TK, nan=.005); HI = C >= .85 * np.nan_to_num(HH, nan=1e9)
A0 = IX.searchsorted(pd.Timestamp("2021-01-04")); T = len(IX); JAN = {y: IX.searchsorted(pd.Timestamp(f"{y}-01-01")) for y in range(2020, 2028)}
FB, FS = .0015, .0025; ME = {"fund": 0, "all": 1, "ens": 2}


def universe(e, vmin=1.5e9): return e[(e.v20 >= vmin) & (e.px >= 60) & (e.late < 200)].sort_values(["t", "time"]).reset_index(drop=True)


def pct_past(X, t, n=60):
    """Percentile of every row among rows filed in the last n sessions up to and including its own day."""
    X = np.asarray(X, float).reshape(len(t), -1); out = np.full(X.shape, np.nan, "float32"); lo = np.searchsorted(t, t - n + 1); hi = np.searchsorted(t, t, side="right")
    for i in range(len(t)):
        P = X[lo[i]:hi[i]]; ok = np.isfinite(P); k = ok.sum(0); r = ((P < X[i]) & ok).sum(0) + .5 * ((P == X[i]) & ok).sum(0) + .5; out[i] = np.where(np.isfinite(X[i]) & (k >= 10), r / np.maximum(k, 1), np.nan)
    return np.clip(out, 0, 1)


def scores(e, fund, price, pen=100., embargo=0):
    t = e.t.to_numpy(); X = np.nan_to_num(pct_past(e[fund + price], t), nan=.5) - .5; wk = e.time.dt.to_period("W").astype(str); y = e.y40.groupby(wk).rank(pct=True).to_numpy() - .5; ok = np.isfinite(y); S = np.full((len(e), 3), np.nan)
    for Y in range(2021, 2027):
        tr = ok & (t + 40 + embargo < JAN[Y]); te = (t >= JAN[Y]) & (t < JAN[Y + 1]); use = (t >= JAN[Y] - 60) & (t < JAN[Y + 1])
        for c, n in ((0, len(fund)), (1, X.shape[1])):
            Z = X[tr][:, :n]; b = np.linalg.solve(Z.T @ Z + pen * np.eye(n), Z.T @ (y[tr] - y[tr].mean())); s = np.full(len(e), np.nan); s[use] = X[use][:, :n] @ b; S[te, c] = pct_past(s, t)[te, 0]
    S[:, 2] = S[:, :2].mean(1); return S


GRID = list(itertools.product(("fund", "all", "ens"), (.7, .8, .9), (0, 1), (15, 25, 40), (1, 10, 30), (0, 1)))


def rule(ev, cut, hi, N, fresh, stop):
    """ev: day -> [(stock, score)]. Returns daily returns and the wanted weights at each close as (day, stock, weight)."""
    pos, cash, cand, eq0 = {}, 1.0, {}, 1.0; sell, buy = set(), []; ret = np.zeros(T, "float32"); D, J_, W_ = [], [], []; ntr = 0
    for d in range(A0, T):
        for j in list(sell):
            if j in pos and not NOSELL[d, j]: p = pos.pop(j); cash += p[0] * O[d, j] * (1 - TK[d - 1, j] - FS); sell.discard(j); ntr += 1
        for j, sc in buy:
            if NOBUY[d, j] or len(pos) >= N or j in pos: continue
            a = min(eq0 / N, cash)
            if a < .2 * eq0 / N: continue
            pos[j] = [a / (O[d, j] * (1 + TK[d - 1, j] + FB)), d, C[d, j]]; cash -= a; cand.pop(j, None)
        eq = cash + sum(p[0] * C[d, j] for j, p in pos.items()); ret[d] = eq / eq0 - 1; eq0 = eq
        for j, sc in ev.get(d, ()):
            if sc > cut: cand[j] = (sc, d)
            else:
                cand.pop(j, None)
                if j in pos: sell.add(j)
        for j, p in pos.items():
            p[2] = max(p[2], C[d, j])
            if d - p[1] >= 250 or (stop and C[d, j] < .75 * p[2]): sell.add(j)
        for j in [j for j, (s, a) in cand.items() if d - a >= fresh]: del cand[j]
        keep = [j for j in pos if j not in sell]; free = N - len(keep); buy = sorted(((j, s) for j, (s, a) in cand.items() if j not in pos and (not hi or HI[d, j])), key=lambda x: -x[1])[:free]
        for j in keep: D.append(d); J_.append(j); W_.append(pos[j][0] * C[d, j] / eq)
        for j, _ in buy: D.append(d); J_.append(j); W_.append(1 / N)
    return ret, (np.array(D, "int32"), np.array(J_, "int32"), np.array(W_, "float32")), ntr


def family(e, S):
    out = []; t, j = e.t.to_numpy(), e.j.to_numpy(); evs = []
    for c in range(3):
        d = {}
        for a, b, s in zip(t, j, S[:, c]):
            if np.isfinite(s): d.setdefault(a, []).append((b, s))
        evs.append(d)
    for m, cut, hi, N, fr, st in GRID: out.append(rule(evs[ME[m]], cut, hi, N, fr, st))
    return out


def sharpe(r): return r.mean() / (r.std() + 1e-9) * 242 ** .5


def choose(fam, k=30, start=A0, years=range(2023, 2027)):
    M = np.array([f[0] for f in fam]); return {Y: np.argsort([-sharpe(m[start:JAN[Y]]) for m in M])[:k] for Y in years}


def target(fam, pick):
    G = np.zeros((T, C.shape[1]), "float32")
    for Y, ks in pick.items():
        for k in ks: d, j, w = fam[k][1]; q = (d >= JAN[Y] - 1) & (d < JAN[Y + 1] - 1); np.add.at(G, (d[q], j[q]), w[q] / len(ks))
    return G


def account(G, a=None, cap=1e8, band=.01, wmin=.005, cost=1., lag=0, b=T, idle=0.):
    """Target weights at the close of d, traded at the open of d+1+lag. Whole lots, 5% of daily value, locks, one tick and fees."""
    a = a or JAN[2023]; n = C.shape[1]; sh = np.zeros(n); cash = cap; eq0 = cap; ret = np.zeros(T); costs = np.zeros(n); led = []; ent = {}; expo = []
    for d in range(a, b):
        g = G[d - 1 - lag]; held = np.where(sh > 0)[0]; nm = np.union1d(held, np.where(g >= wmin)[0]); s = d - 1; tr = []
        for j in nm:
            w = g[j] if g[j] >= wmin else 0.; px = C[s, j]
            if not px > 0 or not R[s, j] > 0: continue
            cur = sh[j] * px / eq0
            if (w == 0 and sh[j] > 0) or abs(w - cur) > band: tr.append((j, (w - cur) * eq0 / px if w else -sh[j], w))
        for j, q, w in sorted(tr, key=lambda x: x[1] * C[s, x[0]]):
            lot = 100 * R[s, j] / C[s, j]; lim = .05 * np.nan_to_num(V[s, j]) / C[s, j]
            if q < 0:
                if NOSELL[d, j]: continue
                q = min(-q, lim); q = sh[j] if q >= sh[j] else np.floor(q / lot) * lot
                if q <= 0: continue
                p = O[d, j] * (1 - cost * (TK[s, j] + FS)); cash += q * p; sh[j] -= q; e = ent[j]; e[2] += q * p
                if sh[j] <= 1e-9: sh[j] = 0; led.append((COLS[j], e[0], d, e[1], e[2])); del ent[j]
            else:
                if NOBUY[d, j]: continue
                p = O[d, j] * (1 + cost * (TK[s, j] + FB)); q = np.floor(min(q, lim, cash / p) / lot) * lot
                if q <= 0: continue
                cash -= q * p; sh[j] += q; e = ent.setdefault(j, [d, 0., 0.]); e[1] += q * p
        cash *= 1 + idle / 242; eq = cash + sh @ C[d]; ret[d] = eq / eq0 - 1; eq0 = eq; expo.append(1 - cash / eq)
    for j, e in ent.items(): led.append((COLS[j], e[0], T, e[1], e[2] + sh[j] * C[b - 1, j]))
    return ret[a:b], pd.DataFrame(led, columns="code t0 t1 paid got".split()), np.mean(expo)


def stat(r, a=None, name=""):
    a = a or JAN[2023]; q = np.cumprod(1 + r); ix = IX[a:a + len(r)]; yrs = (ix[-1] - ix[0]).days / 365.25; y = pd.Series(r, ix).groupby(ix.year).apply(lambda x: 100 * ((1 + x).prod() - 1)).round(1).to_dict()
    dd = 100 * (1 - q / np.maximum.accumulate(np.r_[1, q])[1:]).max(); print(f"{name:44s} {100 * (q[-1] ** (1 / yrs) - 1):6.1f}% Sh {sharpe(r):5.2f} DD {dd:5.1f} {y}", flush=True); return 100 * (q[-1] ** (1 / yrs) - 1), sharpe(r), dd


if __name__ == "__main__":
    import pickle
    src = sys.argv[1]; e = pd.read_parquet(W / f"data/{src}.parquet"); f = json.load(open(W / f"data/{src}_facts.json")) if (W / f"data/{src}_facts.json").exists() else json.load(open(W / "data/facts.json")); e = universe(e)
    S = scores(e, f["fund"], f["price"]); e[["s_fund", "s_all", "s_ens"]] = S; e.to_parquet(W / f"data/{src}_scored.parquet")
    for m, k in ME.items(): print(m, "rank correlation of score with 40-session return by year", {Y: round(float(e[(e.time.dt.year == Y)][[f"s_{m}", "y40"]].corr("spearman").iloc[0, 1]), 3) for Y in range(2021, 2027)})
    fam = family(e, S); pickle.dump([(a, b, c) for a, b, c in fam], open(W / f"data/{src}_fam.pkl", "wb")); pick = choose(fam); G = target(fam, pick); np.save(W / f"data/{src}_G.npy", G)
    M = np.array([x[0] for x in fam]); s0 = JAN[2023]; chain = np.zeros(T)
    for Y, ks in pick.items(): chain[JAN[Y]:JAN[Y + 1]] = M[ks][:, JAN[Y]:JAN[Y + 1]].mean(0)
    stat(chain[s0:], name="mean of the 30 picks' own returns"); stat(M[:, s0:].mean(0), name="all 324 rules")
    r, led, x = account(G); stat(r, name="ONE ACCOUNT"); print("invested", round(x, 2), "trades", len(led), "won", round((led.got > led.paid).mean() * 100, 1), "profit", round((led.got - led.paid).sum() / 1e8, 2))
    p = ((led.got / led.paid - 1) * 100).round(0); q = (led.got - led.paid).sort_values(ascending=False); print("best", [(led.code[i], p[i]) for i in q.index[:6]], "without best 5/10/20", [round((q.sum() - q.iloc[:n].sum()) / 1e8, 2) for n in (5, 10, 20)])
    pd.DataFrame({"date": IX[s0:], "ret": r}).to_csv(W / f"returns_rebuilt_{"report_vote_book" if src == "ev" else src}.csv", index=False)
    stat(account(G, cost=2)[0], name="2x costs"); stat(account(G, lag=1)[0], name="one session later"); stat(EW[s0:] / EW[s0 - 1:-1] - 1, name="average liquid stock"); print("picks 2026", [GRID[i] for i in pick[2026][:8]])
