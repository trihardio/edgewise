"""The two frozen rules and the demo account.
A  Calm breakout: close above the highest close of the prior 250 sessions, ATR(14)% in the lower two thirds of its own last 250 sessions, IHSG gate.
B  Market dip, calm leader: first close with IHSG at least 2% under its 5-session high close; stock in the top fifth of the tier by 12-month return
   over 250-day volatility; the same ATR condition; IHSG gate.
Gate: IHSG above its 200-day average and the 50-day above the 200-day. Tier: 20-day average value Rp 1 bn or more (lib.py's filters).
Both: only when +2.5 ATR would clear the round trip (written as 2 ATR above fees and two ticks); buy the next open; stop 6 ATR; a third off at
+2.5 ATR, then the stop of the rest at full cost; out at the open after 120 sessions."""
from part import *
EXIT = dict(sl=6, f1=1 / 3, tp1=2.5, T=120, buystop=False)


def signals(m, f, P):
    C, Cf, X = m["C"], m["Cf"], m["X"]; u = m["liq"] | m["mid"]; gate = m["bull"].to_numpy()[:, None]
    calm = pd.DataFrame(P["a14"], C.index, C.columns).rolling(250, min_periods=200).rank(pct=True) < .67
    pays = pd.DataFrame(2 * P["a14"] > BUY_FEE + SELL_FEE + 2 * P["tick"], C.index, C.columns)   # +2 ATR must clear the round trip
    calm &= pays
    A = (C > Cf.rolling(250, min_periods=250).max().shift(1)) & calm & u
    dip = X / X.rolling(5).max() - 1 < -.02; first = (dip & ~dip.shift(1, fill_value=False)).to_numpy()[:, None]
    B = (rk(f["smooth"], u) > .8) & calm
    return {"A": A.to_numpy() & gate, "B": B.to_numpy() & gate & first}


def account(P, S, a, b, prio, k=1.0, risk=.01, wmax=.2, openrisk=None, group=None, gmax=3, cap=1e8, sl=6, f1=1 / 3, tp1=2.5, T=120):
    """One cash account, no borrowing. Same bars and fills as part.run; new names in the order of `prio` (higher first)."""
    O, H, L, Cf, tk, ns, cp, R, a14 = (P[x] for x in ("O", "H", "L", "Cf", "tick", "nosell", "copy", "R", "a14")); idx = P["idx"]
    i0, i1 = idx.searchsorted(pd.Timestamp(a)), idx.searchsorted(pd.Timestamp(b)); cash, pos, eq, tr, q = cap, {}, [], [], []
    def sell(j, t, px, share, why):
        nonlocal cash
        p = pos[j]; x = px * (1 - k * tk[t, j]) * (1 - k * SELL_FEE); cash += p["sh"] * share * x; p["got"] += share * x; p["left"] -= share
        if p["left"] <= 1e-9: tr.append((idx[p["t"]], idx[t], j, 100 * (p["got"] / p["cost"] - 1), t - p["t"], why, p["w"], p["r"])); del pos[j]
    for t in range(i0, i1):
        for j in [j for j, p in pos.items() if p["out"]]:
            if np.isfinite(O[t, j]) and not ns[t, j]: sell(j, t, O[t, j], pos[j]["left"], pos[j]["out"])
        e0 = eq[-1] if eq else cap
        for j in q:
            if j in pos or not np.isfinite(O[t, j]) or P["ara"][t, j]: continue
            at = a14[t - 1, j] * Cf[t - 1, j]; raw = O[t, j]; d = sl * at / raw; w = min(wmax, risk / d)
            if openrisk is not None: w = min(w, max(openrisk - sum(p["r"] for p in pos.values() if not p["hit"]), 0) / d)
            if group is not None and sum(group[i] == group[j] for i in pos) >= gmax: continue
            lot = 100 * R[t, j]; rp = np.floor(min(e0 * w, cash) / lot) * lot
            if rp < .005 * e0: continue
            px = raw * (1 + k * tk[t, j]) * (1 + k * BUY_FEE); cash -= rp
            pos[j] = dict(sh=rp / px, cost=px, t=t, w=rp / e0, r=rp / e0 * d, stop=raw - sl * at, tp=raw + tp1 * at, be=raw * (1 + 2 * tk[t, j]) * (1 + BUY_FEE) * (1 + SELL_FEE), left=1., got=0., hit=False, out=None)
        q = []
        for j in list(pos):
            p = pos[j]
            if not np.isfinite(O[t, j]): continue
            if L[t, j] <= p["stop"] and (t > p["t"] or not cp[t, j]):
                if ns[t, j]: p["out"] = p["out"] or "stop"
                else: sell(j, t, min(p["stop"], O[t, j]) if t > p["t"] else p["stop"], p["left"], "be" if p["hit"] else "stop"); continue
            if t > p["t"] and not p["hit"] and H[t, j] >= p["tp"] * (1 + tk[t, j]): sell(j, t, max(p["tp"], O[t, j]), f1, "tp"); p["hit"] = True; p["stop"] = max(p["stop"], p["be"])
        eq.append(cash + sum(p["sh"] * p["left"] * Cf[t, j] for j, p in pos.items()))
        for j, p in pos.items():
            if not p["out"] and t - p["t"] >= T - 1: p["out"] = "time"
        c = np.where(S[t])[0]; q = [j for j in c[np.argsort(-np.nan_to_num(prio[t, c], nan=-1e9), kind="stable")] if j not in pos]
    for j in list(pos): sell(j, i1 - 1, Cf[i1 - 1, j], pos[j]["left"], "open")
    return pd.Series(eq, idx[i0:i1]), pd.DataFrame(tr, columns="in out j pct days why w r".split())


def astats(e, T):
    r = e.pct_change().fillna(0); y = len(r) / 243; w = T.pct * T.w; return dict(cagr=100 * ((e.iloc[-1] / 1e8) ** (1 / y) - 1), sh=r.mean() / r.std() * 243 ** .5, dd=100 * (e / e.cummax() - 1).min(), n_yr=len(T) / y, win=100 * (T.pct > 0).mean(), be=be(T.pct), net=T.pct.mean(), pf=w[w > 0].sum() / -w[w < 0].sum(), R=(T.pct * T.w / 100 / T.r).mean())


def years(e): return {int(y): round(float(v), 1) for y, v in (100 * ((1 + e.pct_change().fillna(0)).groupby(e.index.year).prod() - 1)).items()}
