"""Ranked long-only book on daily bars. Decide at the close of session t, trade at the open of t+1 (Yahoo's open is a copy
of the same day's close in most of 2006-2014, so there the fill is one full session late). Buys skip an open at the upper
limit; sells wait while the bar is locked at the lower limit. Fees 0.15/0.25%, one tick a side, 100-share lots."""
from __future__ import annotations

from lib import *
import common as w1


def prep(m):
    """numpy views plus the price-limit locks per stock."""
    P = {k: m[k].to_numpy(float) for k in "OHLCR"}
    n, s = P["C"].shape
    P["ara"] = np.zeros((n, s), bool); P["nosell"] = np.zeros((n, s), bool)
    day = ((m["C"].index - w1.DAY0).days).to_numpy()
    for j in range(s):
        k = np.where(np.isfinite(P["C"][:, j]))[0]
        if len(k) < 30: continue
        oa, _, ld, fd, ob = w1.lock_flags(day[k], *(P[x][k, j] for x in "OHLC"))
        P["ara"][k, j] = oa; P["nosell"][k, j] = fd | (ob & ld)
    P["Cf"] = m["C"].ffill().to_numpy(float)
    P["tick"] = tick(m["R"].ffill().to_numpy()) / m["R"].ffill().to_numpy(float)
    h, l, pc = P["H"], P["L"], np.vstack([np.full(s, np.nan), P["Cf"][:-1]])
    tr = np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc)))
    P["atr"] = pd.DataFrame(tr).rolling(20, min_periods=10).mean().to_numpy() / P["Cf"]
    P["idx"] = m["C"].index
    return P


def run(P, score, gate, start, end, N=10, keep=25, every=5, cap=1e8, k=1.0, wmax=0.2, gross=1.0, stop=None, trail=None,
        vol=None, gate_exit=True, offset=0, adv=None, adv_frac=0.05, minscore=None, maxhold=None, at_close=False,
        look=None, risk=None, group=None, gmax=3, openrisk=None, scale=None):
    """score: 2-D array, NaN = not eligible. Names stay until their rank falls below `keep`, or the gate shuts, or a stop.
    stop: fraction below entry as a multiple of ATR20 at entry, on the close, sold next open. trail: same, from the highest
    close since entry. vol: 2-D volatility for inverse-volatility weights. Returns (equity Series, trades DataFrame)."""
    idx = P["idx"]; O = P["C"] if at_close else P["O"]
    a, b = idx.searchsorted(pd.Timestamp(start)), idx.searchsorted(pd.Timestamp(end))
    cash, pos, eq, trades, sell_q, buy_q = cap, {}, [], [], {}, []
    nh = 0.0; expo = []; streak = 0
    for t in range(a, b):
        # fills at today's open, decided at yesterday's close
        for j in list(sell_q):
            if not np.isfinite(O[t, j]) or P["nosell"][t, j]: continue
            p = pos.pop(j); px = O[t, j] * (1 - k * P["tick"][t, j]) * (1 - k * SELL_FEE)
            cash += p["sh"] * px
            trades.append((idx[p["t"]], idx[t], j, p["cost"], px, 100 * (px / p["cost"] - 1), t - p["t"], sell_q.pop(j), p["w"], p["atr"]))
        if buy_q:
            e0 = eq[-1] if eq else cap
            for j, w in buy_q:
                if j in pos or not np.isfinite(O[t, j]) or P["ara"][t, j]: continue
                px = O[t, j] * (1 + k * P["tick"][t, j]) * (1 + k * BUY_FEE)
                rp = min(e0 * w, cash)
                if adv is not None: rp = min(rp, adv_frac * adv[t - 1, j])
                lot = 100 * P["R"][t, j] if np.isfinite(P["R"][t, j]) else 100 * O[t, j]
                rp = np.floor(rp / lot) * lot
                if rp <= 0: continue
                pos[j] = dict(sh=rp / px, cost=px, t=t, hi=P["Cf"][t, j], w=rp / e0, atr=P["atr"][t - 1, j]); cash -= rp
            buy_q = []
        mv = sum(p["sh"] * P["Cf"][t, j] for j, p in pos.items())
        eq.append(cash + mv); expo.append(mv / eq[-1])
        # decisions at today's close
        g = bool(gate[t])
        for j, p in pos.items():
            c = P["Cf"][t, j]; p["hi"] = max(p["hi"], c)
            if j in sell_q: continue
            if stop and c < p["cost"] * (1 - stop * p["atr"]): sell_q[j] = "stop"
            elif trail and c < p["hi"] * (1 - trail * p["atr"]): sell_q[j] = "trail"
            elif maxhold and t - p["t"] >= maxhold: sell_q[j] = "time"
            elif gate_exit and not g: sell_q[j] = "gate"
        if ((t - offset) % every == 0 if look is None else look[t]) and g:
            s = score[t]; ok = np.where(np.isfinite(s))[0]
            if len(ok) >= 15:
                order = ok[np.argsort(-s[ok], kind="stable")]; rank = {j: i for i, j in enumerate(order)}
                for j in pos:
                    if j not in sell_q and rank.get(j, 10**6) >= keep: sell_q[j] = "rank"
                free = N - (len(pos) - len(sell_q))
                new = [j for j in order[:max(N, 1) * 2] if j not in pos][:free] if free > 0 else []
                if group is not None and free > 0:       # at most gmax names of one industry
                    cnt = {}; new = []
                    for j in pos:
                        if j not in sell_q: cnt[group[j]] = cnt.get(group[j], 0) + 1
                    for j in order[:N * 3]:
                        if len(new) >= free: break
                        if j in pos or cnt.get(group[j], 0) >= gmax: continue
                        new.append(j); cnt[group[j]] = cnt.get(group[j], 0) + 1
                elif True: new = [j for j in new if rank[j] < N * 2 and (minscore is None or s[j] >= minscore)]
                if vol is not None and new:
                    iv = 1 / vol[t, order[:N]]; base = np.nanmean(iv)
                    buy_q = [(j, min(wmax, gross / N * (1 / vol[t, j]) / base)) for j in new]
                elif risk is not None:                   # stake so that the stop costs `risk` of equity
                    d = (stop or trail) * P["atr"][t]; buy_q = [(j, min(wmax, gross / N, (risk if scale is None else risk * scale[t]) / d[j])) for j in new]
                    if openrisk is not None:
                        room = openrisk - sum(p["w"] * (stop or trail) * p["atr"] for j, p in pos.items() if j not in sell_q); q2 = []
                        for j, w in buy_q:
                            w = min(w, max(room, 0) / d[j]); room -= w * d[j]
                            if w > .005: q2.append((j, w))
                        buy_q = q2
                else: buy_q = [(j, min(wmax, gross / N)) for j in new]
    e = pd.Series(eq, idx[a:b]); T = pd.DataFrame(trades, columns="in out j cost px pct days why w atr".split())
    e.attrs["expo"] = float(np.mean(expo)); return e, T


def stats(e, T=None, mask=None):
    r = e.pct_change().fillna(0)
    if mask is not None: r = r[mask]
    y = len(r) / 243; q = (1 + r).cumprod()
    d = dict(cagr=100 * (q.iloc[-1] ** (1 / y) - 1), sh=r.mean() / r.std() * 243 ** .5 if r.std() > 0 else np.nan, dd=100 * (q / q.cummax() - 1).min())
    if T is not None and len(T):
        w = T.pct[T.pct > 0]; l = T.pct[T.pct <= 0]
        d |= dict(n_yr=len(T) / (len(e) / 243), mean=T.pct.mean(), med=T.pct.median(), win=100 * (T.pct > 0).mean(), be=100 * (-l.mean()) / (w.mean() - l.mean()), days=T.days.mean(), expo=100 * e.attrs["expo"])
    return d


def weekly(idx):
    """True on the last session of each ISO week. Known at that close from the exchange calendar."""
    w = pd.Series(idx.to_period("W"), idx); return (w != w.shift(-1)).to_numpy()


def groups(m):
    import json
    M = json.loads((W1 / "cache/meta.json").read_text()); return [M.get(s, {}).get("industry") or s for s in m["C"].columns]


def zmix(f, names, U, fill=.4):
    s = sum(f[n].where(U).rank(axis=1, pct=True).fillna(fill) for n in names) / len(names)
    return s.where(U & f["mom252"].notna()).to_numpy(float)


def log(name, d, extra=""):
    p = HERE / "versions.csv"; new = not p.exists()
    with p.open("a") as fh:
        if new: fh.write("name,params,odd_cagr,odd_sh,even_cagr,even_sh,all_cagr,all_sh,all_dd\n")
        fh.write(f'{name},"{extra}",' + ",".join(f"{x:.3f}" for x in d) + "\n")
