"""Carry engine: pairs that are long a coin on one venue and short the same number of coins on another, daily, at the 00:00 UTC open.

Everything is a fraction of ONE account, all money counted:
  weight   coin value held / equity
  cap      capital a pair ties up per 1 of coin value (spot 1 + margin rho; perp-perp 2 x rho; coin-margined 1x short: 1)
  idle     1 - sum(weight x cap): earns the 13-week T-bill rate of the day before
Signal at day t uses stamps up to and including t 00:00; the position opens after it and earns from the next stamp."""
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent / "data"
THIN = dict(gs=3.5e-3, ks=3.5e-3, bs=2e-3)                                   # measured 2026-12-23, a $2,000 slice: books.parquet, snap.py
MAJ = {"BTC", "ETH", "BNB", "SOL", "XRP"}
SPOTS = {"spot", "gs", "ks", "bs", "st"}                                    # Binance, Gate, KuCoin, Bybit spot; staked ETH and SOL on Binance
FEE = dict(spot=1e-3, st=1e-3, gs=2e-3, ks=2e-3, bs=1e-3, bn=5e-4, by=5.5e-4, hl=4.5e-4, okx=5e-4, gate=5e-4, cm=5e-4, drb=5e-4)
_c = {}


def P(v, f):
    if (v, f) not in _c:
        _c[v, f] = pd.read_parquet(D / f"p_{v}_{f}.parquet")
    return _c[v, f]


IDX = pd.date_range("2019-12-01", "2026-12-22", tz="UTC")


def tbill():
    s = pd.read_parquet(D / "tbill.parquet").tbill
    s.index = s.index.tz_localize("UTC")
    return (s.reindex(IDX.union(s.index)).ffill().reindex(IDX).shift(1).bfill() / 36500).to_numpy()


def slip(c, k=1.0):
    return k * (2e-4 if c in MAJ else 1e-3)


def features(f, o):
    """Features of one venue's daily funding panel, known at the open of day t."""
    m = {f"m{n}": f.rolling(n, min_periods=max(1, int(n * .8))).mean().shift(1) for n in (1, 3, 7, 14, 30, 60)}
    x = {k: v.clip(-.02, .02) for k, v in m.items()}
    med = x["m7"].median(axis=1)
    x["mk7"] = pd.DataFrame(np.repeat(med.to_numpy()[:, None], f.shape[1], 1), f.index, f.columns)
    btc = f["BTC"].rolling(7).mean().shift(1)
    x["btc7"] = pd.DataFrame(np.repeat(btc.to_numpy()[:, None], f.shape[1], 1), f.index, f.columns)
    x["std14"] = f.rolling(14, min_periods=10).std().shift(1).clip(0, .02)
    x["young"] = (f.notna().cumsum().shift(1) < 90).astype(float).where(f.notna())
    x["m60"] = x["m60"].fillna(x["m30"])
    x["m30"] = x["m30"].fillna(x["m14"])
    x["m60"] = x["m60"].fillna(x["m14"])
    x["min73"] = np.minimum(x["m7"], x["m3"])
    x["pos7"] = x["m7"].clip(lower=0)
    return x


def fit_predict(venues, H=30, lam=1e-3, first=2021):
    """Mean daily funding of the next H days, ridge on all venues' coins, refit each 1 January on what had ended by then."""
    X = {v: features(P(v, "f"), None) for v in venues}
    names = list(X[venues[0]])
    pred = {v: pd.DataFrame(np.nan, P(v, "f").index, P(v, "f").columns) for v in venues}
    Y = {v: P(v, "f").rolling(H, min_periods=int(H * .5)).mean().shift(-(H - 1)).clip(-.01, .01) for v in venues}
    co = {}
    for y in range(first, 2027):
        s = pd.Timestamp(f"{y}-01-01", tz="UTC")
        A, b = np.zeros((len(names) + 1,) * 2), np.zeros(len(names) + 1)
        for v in venues:
            i = IDX < s - pd.Timedelta(days=H)
            M = np.stack([X[v][n].to_numpy()[i] for n in names], -1).reshape(-1, len(names)) * 1e3
            t = Y[v].to_numpy()[i].reshape(-1) * 1e3
            ok = np.isfinite(M).all(1) & np.isfinite(t)
            M = np.c_[np.ones(ok.sum()), M[ok]]
            A += M.T @ M
            b += M.T @ t[ok]
        w = np.linalg.solve(A + lam * A[0, 0] * np.eye(len(A)) * np.r_[0, np.ones(len(names))], b)
        co[y] = w
        j = (IDX >= s) & (IDX < s + pd.DateOffset(years=1))
        for v in venues:
            M = np.stack([X[v][n].to_numpy()[j] for n in names], -1) * 1e3
            pred[v].iloc[np.flatnonzero(j)] = (w[0] + M @ w[1:]) / 1e3
    return pred, pd.DataFrame(co, ["const"] + names)


def simple(venues, a=7):
    """No model: the smaller of the 3-day and a-day mean."""
    return {v: np.minimum(P(v, "f").rolling(3, min_periods=3).mean(), P(v, "f").rolling(a, min_periods=int(a * .8)).mean()).shift(1) for v in venues}


def pairs(combos, rho=1 / 3, qmin=5e6, sqmin=1e6, coins=None, pen=.04, lim=.9):
    """Arrays day x pair for combos [(long venue, short venue)]. A pair may open where both legs have prices, volume and a gap under 3%.
    hit: a day on which one leg moves more than `lim` x its margin."""
    out = {k: [] for k in "name coin L S gain fund gap cost slip cap ok live up down ratio vol crash stake".split()}
    for L, S in combos:
        oL, oS, fS = P(L, "o"), P(S, "o"), P(S, "f")
        for c in oL.columns.intersection(oS.columns).intersection(fS.columns):
            if (coins and c not in coins) or (L not in SPOTS and c not in P(L, "f")):
                continue
            a, b, f = oL[c].to_numpy(), oS[c].to_numpy(), fS[c].to_numpy()
            fl = 0 * f if L in SPOTS else P(L, "f")[c].to_numpy()
            live = np.isfinite(a) & np.isfinite(b)
            if live.sum() < 60:
                continue
            ff = np.nan_to_num(f) - np.nan_to_num(fl)
            an, bn = np.r_[a[1:], np.nan], np.r_[b[1:], np.nan]
            gap = (P(S, "c")[c] / P(L, "c")[c] - 1).shift(1).to_numpy()       # both closes before 00:00: known when the order goes in
            gain, stake, near = (an - a) / a - (bn - b) / a + ff, 0 * a, np.abs(b / a - 1) < .03
            if L == "st":                                                     # the staked coin grows against the plain one: that growth is income, not a gap
                rt = P("st", "c")[c] / P("spot", "c")[c]
                gain, gap = an / a - bn / b + ff, (rt.rolling(30, min_periods=10).median() / rt - 1).shift(1).to_numpy()
                stake, near = np.log(rt).diff().rolling(60, min_periods=20).mean().shift(1).to_numpy(), True
            ok = live & (np.abs(gap) < .03) & near
            vol = np.full(len(IDX), np.inf)
            for v, m in ((L, sqmin if L in SPOTS else qmin), (S, qmin)):
                x = P(v, "q")[c].rolling(30, min_periods=15).median().shift(1).to_numpy()
                ok &= x >= m
                vol = np.fmin(vol, x)
            two = L not in SPOTS
            for k, x in dict(name=f"{c}:{L}>{S}", coin=c, L=L, S=S, gain=gain, stake=stake, fund=ff, gap=gap, cost=FEE[L] + FEE[S], slip=slip(c) + (slip(c) if c in MAJ or L not in THIN else THIN[L]),
                             cap=1.0 if S == "cm" else 2 * rho if two else 1 + rho, ok=ok, live=live & np.isfinite(an) & np.isfinite(bn),
                             up=np.nan_to_num(P(S, "h")[c].to_numpy() / b - 1), down=np.nan_to_num(1 - P(L, "l")[c].to_numpy() / a) if two else 0 * a,
                             vol=vol, crash=P(S, "l")[c].to_numpy() / b - 1, ratio=np.nan_to_num(an / a, nan=1.0)).items():
                out[k].append(x)
    r = {k: np.array(v).T for k, v in out.items()}
    for k in ("gain", "fund", "gap", "up", "down", "ratio", "vol", "crash", "stake"):
        r[k] = r[k].astype(np.float32)
    r["rho"] = rho
    r["hit"] = (np.maximum(r["up"], r["down"]) > lim * rho) & ~np.isin(r["L"], list(SPOTS))      # spot pairs share one wallet a venue: see run()
    r["real"] = np.where(r["hit"], np.minimum(np.nan_to_num(r["gain"]), -pen) - (r["cost"] + r["slip"]).astype(np.float32), r["gain"])   # what a day with a forced close leaves
    return r


FN = [f"{a}_{n}" for a in ("d", "s") for n in ("m1", "m3", "m7", "m14", "m30", "m60", "std14")] + ["gap", "gap7", "gapx", "gstd", "vol14", "mk7", "btc7", "young", "d7pos", "d7neg", "gd3"]


def feats(A):
    """Pair features known at the open of day t: funding difference d_, short leg's own funding s_, price gap and its noise."""
    X = {v: features(P(v, "f"), None) for v in (set(A["S"]) | set(A["L"])) - SPOTS}
    n = len(A["name"])
    F = np.full((len(IDX), n, len(FN)), np.nan, np.float32)
    for j in range(n):
        c, L, S = A["coin"][j], A["L"][j], A["S"][j]
        d = {}
        for k in ("m1", "m3", "m7", "m14", "m30", "m60", "std14"):
            s = X[S][k][c].to_numpy()
            l = 0 if L in SPOTS else X[L][k][c].to_numpy()
            d["d_" + k] = s + l if k == "std14" else s - l
            d["s_" + k] = s
        g = pd.Series(A["gap"][:, j].astype(float)).clip(-.03, .03)
        d["gap"], d["gap7"], d["gstd"] = g, g.rolling(7, min_periods=4).mean(), g.diff().rolling(14, min_periods=8).std()
        d["gapx"] = g - g.rolling(30, min_periods=10).mean()
        d["gd3"] = g - g.shift(3)
        d["vol14"] = (pd.Series(np.log(A["ratio"][:, j].astype(float))).abs().rolling(14, min_periods=8).mean().shift(1) / 10).clip(0, .02)
        for k in ("mk7", "btc7", "young"):
            d[k] = X[S][k][c].to_numpy() * (1e-3 if k == "young" else 1)
        d["d7pos"], d["d7neg"] = np.maximum(d["d_m7"], 0), np.minimum(d["d_m7"], 0)
        F[:, j] = np.stack([np.asarray(d[k], float) for k in FN], -1)
    return F * 1e3


def fit_pairs(A, F, H, lam=3e-3, first=2021, clip=.05, kind="ridge", seed=0, stop=2027):
    """Predicted gain a day over the next H days (funding and gap together), refit each 1 January on trades that had ended. Only rows that could open count."""
    g = pd.DataFrame(np.nan_to_num(A["real"].astype(float)))
    Y = (g.rolling(H, min_periods=H).sum().shift(-(H - 1)).clip(-clip, clip) * 1e3).to_numpy(np.float32)
    pred = np.full(A["gain"].shape, np.nan, np.float32)
    ok = A["ok"] & np.isfinite(F).all(-1) & np.isfinite(Y)
    fin = A["live"] & np.isfinite(F).all(-1)
    W = {}
    for y in range(first, stop):
        s, e = IDX.get_indexer([pd.Timestamp(f"{y}-01-01", tz="UTC")])[0], min(IDX.searchsorted(pd.Timestamp(f"{y + 1}-01-01", tz="UTC")), len(IDX))
        tr = ok.copy()
        tr[s - H:] = False
        if tr.sum() < 2000:
            continue
        M, t = F[tr].astype(np.float64), Y[tr].astype(np.float64)
        q = np.zeros_like(fin)
        q[s:e] = fin[s:e]
        if kind == "ridge":
            mu, sd = M.mean(0), M.std(0) + 1e-9
            Z = (M - mu) / sd
            w = np.linalg.solve(Z.T @ Z + lam * len(Z) * np.eye(Z.shape[1]), Z.T @ (t - t.mean()))
            pred[q] = ((F[q] - mu) / sd) @ w + t.mean()
            W[y] = w
        else:
            from sklearn.ensemble import HistGradientBoostingRegressor as G
            m = G(max_iter=150, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=max(200, len(M) // 300), l2_regularization=20, max_features=.5,
                  early_stopping=False, random_state=seed).fit(M, t)
            pred[q] = m.predict(F[q])
            W[y] = np.zeros(len(FN))
    return pred / 1e3 / H, pd.DataFrame(W, FN)


def run(A, pred, tb, start, end, slots=20, gross=1.0, hold=30, hurdle=1.0, leave=.5, majcap=3.0, k=1.0, trim=1.35, idle=1.0, rand=None, log=None,
        maxhold=400, lag=0, pen=.04, buf=0.0, aum=None, part=.01, adl=None, swap=None, gx=None, gu=None, halt=0.0):
    """gross: share of the account that may be tied up. Open when predicted gain over `hold` days, less the round trip and `buf`, beats
    `hurdle` x T-bill on the capital; leave when the prediction is under `leave` x T-bill on it. A `hit` day (perp-perp: one leg moves past its
    margin; spot-perp: the shorts of one venue together lose 0.9 of the margin there) closes the pair by force: the day's loss if it was one, never a gain, and at least `pen` of the coin value, plus the usual cost."""
    i0, i1 = IDX.get_indexer([pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")])
    n = A["gain"].shape[1]
    w, tgt, age = np.zeros(n), np.zeros(n), np.zeros(n, int)
    side = k * (A["cost"] + A["slip"])
    cap = A["cap"]
    maj = np.array([c in MAJ for c in A["coin"]])
    unit = np.where(maj, majcap, 1.0) * gross / slots * A.get("mult", 1.0)            # mult: bigger slots for some pairs (combo.py)
    ret, dep, forced = np.zeros(i1 - i0), np.zeros(i1 - i0), 0
    ent, acc = np.zeros(n, int), np.zeros(n)
    rng = np.random.default_rng(rand) if rand is not None else None
    hit, spot, wal = A["hit"], np.isin(A["L"], list(SPOTS)) & (cap != 1.0), {v: A["S"] == v for v in set(A["S"])}
    for d in range(i0, i1):
        r = 0.0
        pr, need = pred[d - lag], tb[d] * cap
        on = w > 0
        out = on & (~A["live"][d] | (np.nan_to_num(pr, nan=-1) < leave * need if rng is None else rng.random(n) < 1 / hold) | (age >= maxhold))
        if gx is not None:                                                    # perp under the spot at the last close: take that gain and come back later
            out |= on & (A["gap"][d - lag] < -gx)
        if gu is not None:                                                    # perp has come loose above the spot: the hedge no longer holds, leave
            out |= on & (A["gap"][d - lag] > gu)
        if swap is not None and rng is None and on.any() and (w * cap).sum() > .85 * gross:
            v = np.nan_to_num(pr, nan=-1) * hold / cap                        # full: give up the weakest pair when a new one pays its round trip and `swap` more
            c2 = np.where(A["ok"][d] & A["live"][d] & ~on & ~np.isin(A["coin"], A["coin"][on]), v - 2 * side / cap, -9)
            best, weak = np.sort(c2)[::-1], [j for j in np.argsort(np.where(on & ~out, v, 9)) if on[j] and not out[j]]
            for q, j in zip(best, weak):
                if q <= v[j] + swap:
                    break
                out[j] = True
        if out.any():
            r -= (w * side)[out].sum() + halt * w[out & ~A["live"][d]].sum()    # halt: extra loss when a leg stops trading and cannot be sold at the last price
            if log is not None:
                log += [(A["name"][j], IDX[ent[j]], IDX[d], acc[j] - side[j], tgt[j] / cap[j]) for j in np.flatnonzero(out)]
            w[out], age[out] = 0, 0
        fat = (w > 0) & (w * cap > trim * np.maximum(tgt, 1e-12))
        if fat.any():
            r -= ((w - tgt / cap) * side)[fat].sum()
            w[fat] = (tgt / cap)[fat]
        used = (w * cap).sum()
        can = A["ok"][d] & A["live"][d] & (w == 0)
        if gx is not None:
            can &= A["gap"][d - lag] > -gx / 2
        if rng is None:
            edge = np.nan_to_num(pr, nan=-1) * hold - 2 * side - hurdle * need * hold - buf
            can &= edge > 0
            order = np.flatnonzero(can)[np.argsort(-(edge / cap)[can])]
        else:
            order = rng.permutation(np.flatnonzero(can))
        held = {A["coin"][j] for j in np.flatnonzero(w)}
        for j in order:
            if used + .3 * unit[j] > gross:
                break
            if A["coin"][j] in held:
                continue
            u = min(unit[j], gross - used)
            if aum:                                                           # no order above `part` of the thinner leg's daily dollar volume
                u = min(u, part * float(A["vol"][d, j]) / aum * cap[j])
            w[j], tgt[j], ent[j], acc[j] = u / cap[j], u, d, -side[j]
            r -= w[j] * side[j]
            used += u
            held.add(A["coin"][j])
        g = np.where(w > 0, np.nan_to_num(A["gain"][d]), 0).astype(float)
        f = hit[d] & (w > 0)
        for m in wal.values():                                                # every short on a venue at its high at once, against that venue's margin
            m = m & spot & (w > 0)
            if m.any():
                need_, have = w * A["up"][d] * m, .9 * A["rho"] * (w * m).sum()
                for j in np.argsort(-need_)[: m.sum()]:
                    if need_.sum() <= have:
                        break
                    f[j], need_[j] = True, 0
        g[f] = np.minimum(g[f], -k * pen) - side[f]
        if adl:                                                               # (fall, loss): the exchange closes the winning short in a crash, the spot is sold late
            g[(A["crash"][d] < -adl[0]) & (w > 0)] -= adl[1]
        r += (w * g).sum() + idle * max(0.0, 1 - used) * tb[d]
        acc[w > 0] += g[w > 0]
        dep[d - i0] = used
        if f.any():
            forced += f.sum()
            if log is not None:
                log += [(A["name"][j], IDX[ent[j]], IDX[d], acc[j], tgt[j] / cap[j]) for j in np.flatnonzero(f)]
            w[f], age[f] = 0, 0
        w = w * A["ratio"][d] / (1 + r)
        age[w > 0] += 1
        ret[d - i0] = r
    return pd.Series(ret, IDX[i0:i1]), pd.Series(dep, IDX[i0:i1]), int(forced)


def lay(A, p):
    """venue panel -> day x pair: the short leg's number less the long leg's."""
    o = np.empty(A["gain"].shape, np.float32)
    for j, (c, L, S) in enumerate(zip(A["coin"], A["L"], A["S"])):
        o[:, j] = p[S][c].to_numpy() - (0 if L in SPOTS else p[L][c].to_numpy())
    return o + A["stake"]


def show(tag, A, p, tb, start="2021-01-01", end="2026-11-27", **k):
    x, dep, fo = run(A, p, tb, start, end, **k)
    x2, xl = run(A, p, tb, start, end, **{**k, "k": 2})[0], run(A, p, tb, start, end, **{**k, "lag": 1})[0]
    print(tag, k, list(stats(x, tb).values()), list(years(x).values()), "dep", [round(float(v), 2) for v in dep.groupby(dep.index.year).mean()], "f", fo,
          "2x", stats(x2, tb)["xs"], "lag", stats(xl, tb)["xs"], flush=True)
    return x


def stats(x, tb=None):
    eq = (1 + x).cumprod()
    e = x - pd.Series(tb, IDX).reindex(x.index) if tb is not None else x
    r = dict(cagr=(eq.iloc[-1] ** (365 / len(x)) - 1) * 100, xs=e.mean() * 36500, sr=e.mean() / e.std() * 365 ** .5,
             dd=-((eq / eq.cummax()).min() - 1) * 100, worst=x.min() * 100)
    return {a: round(float(b), 2) for a, b in r.items()}


def years(x):
    return {int(y): round(float((1 + g).prod() - 1) * 100, 1) for y, g in x.groupby(x.index.year)}
