"""Follow-up, description only (asked by the lead after the sealed read): the 5% open-risk cap counted to the first stop or to the
trailing line. No size, cut or pyramid layer. Risk per position = shares x max(0, entry price - line), line = max(first stop, trailing line at
the last close) or the first stop alone, so a position at or above break-even counts zero and never frees room for others."""
from lib18 import *
import importlib.util, json


def book(P, Rs, a, b, cap=1e8, k=1.0, risk=.01, wmax=.2, seed=0, heat=.05, mode="init", ban=()):
    """lib18.acct without layers, for one or more rules on one account; a held stock takes no second position."""
    O, H, L, Cf, tk = (P[x] for x in ("O", "H", "L", "Cf", "tick")); rng = np.random.default_rng(seed); a14 = Rs[0]["a"]; ban = set(ban)
    LN = [R["ma"] if np.isinf(R["tr"]).any() else R["tr"] for R in Rs]; days = ((P["idx"] - w1.DAY0).days).to_numpy()
    cash, pos, orders, sell, eq, pnl, rec = cap, {}, [], {}, [], {}, []
    def close(j, t, px):
        nonlocal cash
        p = pos.pop(j); x = px * (1 - k * tk[t, j]) * (1 - k * SELL_FEE) * p["sh"]; cash += x; pnl[j] = pnl.get(j, 0) + x - p["paid"]
    def orisk(p, j, t): return p["sh"] * max(0., p["raw"] - max(p["stop"], np.nan_to_num(LN[p["q"]][t, j], nan=0.) if mode == "trail" else 0.))
    for t in range(a, b):
        for j in list(sell):
            if np.isfinite(O[t, j]) and not P["nosell"][t, j]: sell.pop(j); close(j, t, O[t, j])
        e0 = eq[-1] if eq else cap; rng.shuffle(orders); keep = []; hr = sum(orisk(p, j, t - 1) for j, p in pos.items())
        for j, lvl, at, n, q in orders:
            if j in pos or not np.isfinite(O[t, j]):
                if n > 1 and j not in pos: keep.append((j, lvl, at, n - 1, q))
                continue
            if H[t, j] >= lvl and not P["ara"][t, j]:
                raw = max(O[t, j], lvl); px = raw * (1 + k * tk[t, j]) * (1 + k * BUY_FEE); rp = min(e0 * min(wmax, risk * raw / (3 * at)), cash)
                rp = min(rp, max(0, heat * e0 - hr) * raw / (3 * at)); lot = 100 * P["R"][t, j]; rp = np.floor(rp / lot) * lot
                if rp > 0: pos[j] = dict(sh=rp / px, raw=raw, t=t, stop=raw - 3 * at, paid=rp, q=q); cash -= rp; hr += rp * 3 * at / raw
            elif n > 1: keep.append((j, lvl, at, n - 1, q))
        orders = keep
        for j in list(pos):
            p = pos[j]
            if np.isfinite(L[t, j]) and L[t, j] <= p["stop"] and not P["nosell"][t, j] and j not in sell: close(j, t, min(p["stop"], O[t, j]) if t > p["t"] else p["stop"])
        js = list(pos); v = np.array([pos[j]["sh"] * Cf[t, j] for j in js]); e = cash + v.sum(); eq.append(e)
        if js:                                              # two sessions at the lower limit in force on the next session
            r = np.nan_to_num(P["R"][t, js], nan=1000.); d = np.full(len(js), days[min(t + 1, len(days) - 1)]); l1 = w1.limits(d, r)[1] / 100; l2 = w1.limits(d, r * (1 - l1))[1] / 100; w1_, w2 = w1._tiers(r) / 100, 0
            w2 = w1._tiers(r * (1 - w1_)) / 100; st = (v * (1 - (1 - l1) * (1 - l2))).sum() / e; sw = (v * (1 - (1 - w1_) * (1 - w2))).sum() / e
        else: st = sw = 0.
        rec.append((len(js), v.sum() / e, st, sw, sum(orisk(pos[j], j, t) for j in js) / e, sum(pos[j]["sh"] * max(0., pos[j]["raw"] - pos[j]["stop"]) for j in js) / e))
        for j, p in pos.items():
            R = Rs[p["q"]]; c = Cf[t, j]
            if j not in sell and (c < R["tr"][t, j] or c < R["ma"][t, j] or t - p["t"] >= R["T"] - 1): sell[j] = 1
        have = {(o[0], o[4]) for o in orders}
        for q, R in enumerate(Rs): orders += [(j, H[t, j] * (1 + tk[t, j]), a14[t, j], 2, q) for j in np.where(R["s"][t])[0] if j not in pos and (j, q) not in have and j not in ban]
    for j in list(pos): close(j, b - 1, Cf[b - 1, j])
    e = pd.Series(eq, P["idx"][a:b]); return e, pd.DataFrame(rec, e.index, columns="n inv stress stressw cnt first".split()), pnl


def meas(e, D):
    s = stats(e); f5 = (e / e.shift(5) - 1).min()
    return dict(cagr=s["cagr"], sh=s["sh"], dd=s["dd"], n_avg=D.n.mean(), n_max=D.n.max(), inv_avg=100 * D.inv.mean(), inv_max=100 * D.inv.max(), d1=100 * e.pct_change().min(), d5=100 * f5, st_max=-100 * D.stress.max(), st_avg=-100 * D.stress.mean(), stw_max=-100 * D.stressw.max(), first_max=100 * D["first"].max(), cnt_max=100 * D.cnt.max())


def block(name, P, RR, S, E, n=15):
    idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp(S)), idx.searchsorted(pd.Timestamp(E)); rows, yrs = [], []; sets = {"v10": ["v10"], "alt": ["alt"], "calm": ["calm"], "v10+alt": ["v10", "alt"]}
    def go(Rs, tag, port, k=1., seeds=range(n), **kw):
        X = [book(P, Rs, a, b, k=k, seed=s, **kw) for s in seeds]; Q = pd.DataFrame([meas(e, D) for e, D, _ in X]); rows.append(dict(period=name, port=port, count=tag, cost=k) | Q.median().to_dict() | dict(d1_worst=Q.d1.min(), d5_worst=Q.d5.min(), st_worst=Q.st_max.min(), cap=100 * kw.get("heat", .05)))
        if k == 1.: Y = pd.DataFrame([100 * ((1 + e.pct_change().fillna(e.iloc[0] / 1e8 - 1)).groupby(e.index.year).prod() - 1) for e, _, _ in X]).median(); yrs.extend(dict(period=name, port=port, count=tag, year=int(y), ret=v) for y, v in Y.items())
        return X, Q.median()
    for port, rs in sets.items():
        Rs = [RR[r] for r in rs]; ex = {}
        for mode in ("init", "trail"):
            for k in (1., 2.):
                X, q = go(Rs, mode, port, k, mode=mode)
                if k == 1.:
                    ex[mode] = q.inv_avg; g = pd.Series(0., range(P["C"].shape[1]))
                    for _, _, p in X: g = g.add(pd.Series(p), fill_value=0)
                    go(Rs, mode + " ex10", port, mode=mode, ban=g.nlargest(10).index)
        lo, hi = .05, .60; f = lambda h: np.mean([100 * book(P, Rs, a, b, seed=s, heat=h)[1].inv.mean() for s in range(5)]); top = f(hi)
        if top <= ex["trail"]: lo = hi
        else:
            for _ in range(8): mid = (lo + hi) / 2; lo, hi = (mid, hi) if f(mid) < ex["trail"] else (lo, mid)
        for k in (1., 2.): go(Rs, "init matched", port, k, heat=hi)
    return rows, yrs


if __name__ == "__main__":
    part = sys.argv[1]
    if part == "official":
        m = load(sealed=True); X = m["X"]; del m; sp = importlib.util.spec_from_file_location("s17", HERE / "sealed.py"); s17 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s17); m = s17.official(False, X); S, E = "2022-12-01", "2026-12-12"
    else: m = load(sealed=part == "sealed"); S, E = ("2020-01-01", "2026-12-12") if part == "sealed" else ("2005-01-01", "2020-01-01")
    feats(m); P = prep(m); RR = rules(m, P, m["liq"] | m["mid"]); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp(S)), idx.searchsorted(pd.Timestamp(E)); gap = 0.
    for r in RR:
        for mode in ("init", "trail"):
            for s in (0, 1): gap = max(gap, float((acct(P, RR[r], a, b, seed=s, heat=.05, heatmode=mode)[0] / book(P, [RR[r]], a, b, seed=s, mode=mode)[0] - 1).abs().max()))
    print(part, "largest equity gap to lib18.acct", gap); assert gap < 1e-9
    rows, yrs = block(part, P, RR, S, E); pd.DataFrame(rows).round(3).to_csv(f"out/heat_{part}.csv", index=False); pd.DataFrame(yrs).round(2).to_csv(f"out/heat_years_{part}.csv", index=False); print("done")
