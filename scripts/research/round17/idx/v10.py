"""Incumbent v10 on the same panel, dates, costs and gate: buy stop one tick above the signal high, live 2 sessions; 3 ATR(14)
stop (intrabar, gap at the open); chandelier 22/3 or close under the 100-day average -> next open; 60 sessions. Account: 1% risk a
trade, 20% position limit, cash only. Same-day order ties are shuffled (seeded); the lab reports the median of the seeds."""
from book import *


def v10_signals(m, P, U, bull):
    C = m["C"]; Cf = m["Cf"]; hh = Cf.rolling(250, min_periods=250).max()
    tr = pd.DataFrame(np.fmax(P["H"] - P["L"], np.fmax(abs(P["H"] - np.vstack([P["Cf"][:1], P["Cf"][:-1]])), abs(P["L"] - np.vstack([P["Cf"][:1], P["Cf"][:-1]])))), C.index, C.columns)
    a14 = tr.ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean(); a22 = tr.ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean()
    ap = a14 / Cf * 100; pr = ap.rolling(250, min_periods=200).rank(pct=True) * 100
    ma = lambda n: Cf.rolling(n, min_periods=int(.9 * n)).mean()
    s = (Cf / Cf.shift(252) - 1 > .269) & (C > hh.shift(1)) & (hh.shift(1) <= hh.shift(21)) & (ma(50) > ma(200)) & (pr < 67) & U
    s = s & bull.to_numpy()[:, None]
    return s.to_numpy(), a14.to_numpy(float), (Cf.rolling(22, min_periods=20).max() - 3 * a22).to_numpy(float), ma(100).to_numpy(float)


def run_v10(P, sg, start, end, cap=1e8, k=1.0, risk=.01, wmax=.2, seed=0, vol_target=None):
    s, a14, trail, m100 = sg; idx = P["idx"]; O, H, L, C, Cf = (P[x] for x in ("O", "H", "L", "C", "Cf")); rng = np.random.default_rng(seed)
    a, b = idx.searchsorted(pd.Timestamp(start)), idx.searchsorted(pd.Timestamp(end)); cash = cap; pos = {}; eq = []; tr = []; sell = {}; orders = []; expo = []
    def close(j, t, px, why):
        nonlocal cash
        p = pos.pop(j); x = px * (1 - k * P["tick"][t, j]) * (1 - k * SELL_FEE); cash += p["sh"] * x
        tr.append((idx[p["t"]], idx[t], j, p["cost"], x, 100 * (x / p["cost"] - 1), t - p["t"], why, p["w"], p["atr"]))
    for t in range(a, b):
        for j in list(sell):
            if np.isfinite(O[t, j]) and not P["nosell"][t, j]: close(j, t, O[t, j], sell.pop(j))
        e0 = eq[-1] if eq else cap; rng.shuffle(orders); keep = []
        for j, lvl, at, n in orders:
            if j in pos or not np.isfinite(O[t, j]): 
                if n > 1 and j not in pos: keep.append((j, lvl, at, n - 1))
                continue
            if H[t, j] >= lvl and not P["ara"][t, j]:
                raw = max(O[t, j], lvl); px = raw * (1 + k * P["tick"][t, j]) * (1 + k * BUY_FEE); rp = min(e0 * min(wmax, risk * raw / (3 * at)), cash)
                lot = 100 * P["R"][t, j]; rp = np.floor(rp / lot) * lot
                if rp > 0: pos[j] = dict(sh=rp / px, cost=px, t=t, w=rp / e0, atr=at / raw, stop=raw - 3 * at); cash -= rp
            elif n > 1: keep.append((j, lvl, at, n - 1))
        orders = keep
        for j in list(pos):
            p = pos[j]
            if np.isfinite(L[t, j]) and L[t, j] <= p["stop"] and not P["nosell"][t, j] and j not in sell:
                close(j, t, min(p["stop"], O[t, j]) if t > p["t"] else p["stop"], "stop")
        mv = sum(p["sh"] * Cf[t, j] for j, p in pos.items()); eq.append(cash + mv); expo.append(mv / eq[-1])
        for j, p in pos.items():
            if j not in sell and (Cf[t, j] < trail[t, j] or Cf[t, j] < m100[t, j] or t - p["t"] >= 59): sell[j] = "exit"
        have = {x[0] for x in orders}
        orders += [(j, H[t, j] * (1 + P["tick"][t, j]), a14[t, j], 2) for j in np.where(s[t])[0] if j not in pos and j not in have]
    e = pd.Series(eq, idx[a:b]); e.attrs["expo"] = float(np.mean(expo))
    return e, pd.DataFrame(tr, columns="in out j cost px pct days why w atr".split())


if __name__ == "__main__":
    m = load(); f = feats(m); P = prep(m); rows = []
    for un, U in (("liq", m["liq"]), ("1bn", m["liq"] | m["mid"])):
        sg = v10_signals(m, P, U, m["bull"]); print(un, "signals", sg[0].sum())
        for tag, kw in (("v10", {}), ("v10 2x cost", dict(k=2)), ("v10 risk 2%", dict(risk=.02))):
            z = []
            for sd in range(15):
                e, T = run_v10(P, sg, "2005-01-01", "2020-01-01", seed=sd, **kw); o = odd(e.index); x, y, c = stats(e, None, o), stats(e, None, ~o), stats(e, T)
                z.append([x["cagr"], x["sh"], y["cagr"], y["sh"], c["cagr"], c["sh"], c["dd"], c["n_yr"], c["mean"], c["win"], c["be"], c["days"], c["expo"]])
            rows.append([un + " " + tag] + list(np.median(z, axis=0)))
    print(pd.DataFrame(rows, columns="name odd sh even sh all sh dd n_yr mean win be days expo".split()).round(2).to_string(index=False))
