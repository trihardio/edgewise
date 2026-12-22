"""Round 18 IDX core lab. Parents (52w v10, Alt v4, Calm v5) as signal/exit arrays on round 17's panel, per-signal trades and
an account simulator with switchable layers. Layers off = round 17's run_v10 (checked by t0.py)."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
L18 = Path(__file__).resolve().parent
sys.path.insert(0, str(L18.parents[1] / "round17/idx"))
from book import *   # noqa  (load, feats, prep, stats, odd, tick, BUY_FEE, SELL_FEE, pd, np)


def rules(m, P, U):
    C, O, H, L, V, Cf = (m[k] for k in ("C", "O", "H", "L", "V", "Cf")); bull = m["bull"].to_numpy()[:, None]
    pc = np.vstack([P["Cf"][:1], P["Cf"][:-1]]); fr = lambda x: pd.DataFrame(x, C.index, C.columns)
    tr = fr(np.fmax(P["H"] - P["L"], np.fmax(abs(P["H"] - pc), abs(P["L"] - pc))))
    a14 = tr.ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean(); a22 = tr.ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean()
    ap = a14 / Cf * 100; pr = ap.rolling(250, min_periods=200).rank(pct=True) * 100
    ma = lambda n: Cf.rolling(n, min_periods=int(.9 * n)).mean()
    m20, m50, m100, m200 = ma(20), ma(50), ma(100), ma(200); hh = Cf.rolling(250, min_periods=250).max(); h22 = Cf.rolling(22, min_periods=20).max()
    yr, new = Cf / Cf.shift(252) - 1 > .269, (C > hh.shift(1)) & (hh.shift(1) <= hh.shift(21)) & (m50 > m200) & (pr < 67) & U & bull
    alt = new & (ap <= 6) & (V / V.rolling(20, min_periods=18).mean() > 1.2) & (C >= L + .5 * (H - L)) & (m50 > m50.shift(20))
    rng = (H - L).where(H > L); mf = (((C - L) - (H - C)) / rng * V).rolling(20, min_periods=10).sum() / V.rolling(20, min_periods=18).sum()
    bw = 4 * Cf.rolling(20).std() / m20; bw = bw.rolling(250, min_periods=200).rank(pct=True) * 100
    n = sum(x.astype("int8") for x in (mf > 0, C > 1.2 * m200, Cf / Cf.shift(120) - 1 > .30, m200 > 1.035 * m200.shift(20), bw > 25, Cf > 1.016 * Cf.shift(1)))
    calm = yr & (m50 > m200) & (C > m50) & (Cf > m20) & (Cf.shift(1) <= m20.shift(1)) & (pr < 50) & (Cf / m20 - 1 < .03) & (n >= 3) & U & bull
    f = lambda x: x.to_numpy(float); a = f(a14); no = np.full(a.shape, -np.inf)
    return {"v10": dict(s=f(new & yr) > 0, a=a, tr=f(h22 - 3 * a22), ma=f(m100), T=60), "alt": dict(s=f(alt) > 0, a=a, tr=f(h22 - 4 * a22), ma=f(m100), T=60),
            "calm": dict(s=f(calm) > 0, a=a, tr=no, ma=f(m50), T=126)}


def trades(P, R, a, b, k=1.0):
    """Every signal as its own trade (one at a time per stock), no account."""
    O, H, L, Cf = (P[x] for x in ("O", "H", "L", "Cf")); out = []
    for j in np.where(R["s"][a:b].any(axis=0))[0]:
        busy = -1
        for s in a + np.where(R["s"][a:b, j])[0]:
            if s <= busy: continue
            lvl = H[s, j] * (1 + P["tick"][s, j]); e = None
            for t in range(s + 1, min(s + 3, b)):
                if np.isfinite(O[t, j]) and H[t, j] >= lvl and not P["ara"][t, j]: e = t; break
            if e is None: continue
            raw = max(O[e, j], lvl); cost = raw * (1 + k * P["tick"][e, j]) * (1 + k * BUY_FEE); at = R["a"][s, j]; stop = raw - 3 * at; q = False; x = None; t = e
            while t < b:
                ok = np.isfinite(O[t, j]) and not P["nosell"][t, j]
                if q and ok: x = O[t, j]; break
                if not q and ok and L[t, j] <= stop: x = min(stop, O[t, j]) if t > e else stop; break
                if Cf[t, j] < R["tr"][t, j] or Cf[t, j] < R["ma"][t, j] or t - e >= R["T"] - 1: q = True
                t += 1
            if x is None: x, t = Cf[b - 1, j], b - 1
            net = x * (1 - k * P["tick"][t, j]) * (1 - k * SELL_FEE); out.append((s, e, t, j, raw, cost, at, x, net / cost - 1, (net / cost - 1) / (3 * at / raw))); busy = t
    return pd.DataFrame(out, columns="s e x j raw cost at xp ret r".split())


def acct(P, R, a, b, cap=1e8, k=1.0, risk=.01, wmax=.2, seed=0, rs=None, day=None, block=None, cut=None, cutf=.5, cutwhich="all",
         pyr=None, pmax=1, pconf=True, key=None, heat=None, heatmode="init", ownvol=None, full=False):
    """rs[t,j], day[t]: size scale fixed at the signal's close. block[t]: no buying at the open after close t. cut[t] or cut[t,j]: sell
    `cutf` of a holding at the next open, once a holding. pyr: add a unit when the close is `pyr` R above entry and the trail is over the
    entry cost. key[t,j]: higher is bought first. heat: open-risk limit, from the first stop or from the trail. ownvol: (target, n)."""
    s, a14, tr, ma, T = (R[x] for x in ("s", "a", "tr", "ma", "T")); O, H, L, Cf, tk = (P[x] for x in ("O", "H", "L", "Cf", "tick")); rng = np.random.default_rng(seed)
    if np.isinf(tr).any(): tr = ma                      # Calm has no trail: its 50-day average is the exit line
    cash, pos, eq, out, sell, orders, part, adds, nt = cap, {}, [], [], {}, [], {}, [], np.zeros(b - a)
    def sellp(j, t, px, frac):
        nonlocal cash
        p = pos[j]; x = px * (1 - k * tk[t, j]) * (1 - k * SELL_FEE); n = p["sh"] * frac; cash += n * x; p["got"] += n * x; p["sh"] -= n
        if frac == 1:
            pos.pop(j); out.append((p["t"], t, j, p["paid"], p["got"], (p["got"] - p["paid"]) / p["risk"], p["risk"] / p["e0"], p["n"], p["why"]))
    def orisk(p, j, t): return p["sh"] * max(0., p["raw"] - max(p["stop"], np.nan_to_num(tr[t, j], nan=0.) if heatmode == "trail" else 0.))
    for t in range(a, b):
        for j in list(sell):
            if np.isfinite(O[t, j]) and not P["nosell"][t, j]: pos[j]["why"] = sell.pop(j); part.pop(j, None); sellp(j, t, O[t, j], 1)
        for j in list(part):
            if np.isfinite(O[t, j]) and not P["nosell"][t, j]: sellp(j, t, O[t, j], part.pop(j)) if j in pos else part.pop(j)
        e0 = eq[-1] if eq else cap; dead = block is not None and t > a and block[t - 1]
        for j in adds:                                     # second unit at the open
            if j not in pos or not np.isfinite(O[t, j]) or P["ara"][t, j] or dead: continue
            p = pos[j]; o = O[t, j]; dist = o - tr[t - 1, j]
            if dist <= 0: continue
            rp = min(risk * e0 * o / dist, p["rp0"] if pconf else 1e99, wmax * e0 - p["sh"] * o, cash); lot = 100 * P["R"][t, j]; rp = np.floor(rp / lot) * lot
            if rp > 0: p["sh"] += rp / (o * (1 + k * tk[t, j]) * (1 + k * BUY_FEE)); p["paid"] += rp; cash -= rp; p["n"] += 1; p["stop"] = max(p["stop"], p["raw"]); p["last"] = o
        adds = []
        rng.shuffle(orders); keep = []
        if key is not None: orders.sort(key=lambda q: -q[4])
        hr = sum(orisk(p, j, t - 1) for j, p in pos.items()) if heat else 0
        for q in orders:
            j, lvl, at, n, _, sc = q
            if j in pos or not np.isfinite(O[t, j]):
                if n > 1 and j not in pos: keep.append((j, lvl, at, n - 1, q[4], sc))
                continue
            if H[t, j] >= lvl and not P["ara"][t, j] and not dead:
                raw = max(O[t, j], lvl); px = raw * (1 + k * tk[t, j]) * (1 + k * BUY_FEE); rp = min(e0 * min(wmax, risk * sc * raw / (3 * at)), cash)
                if heat: rp = min(rp, max(0, heat * e0 - hr) * raw / (3 * at))
                lot = 100 * P["R"][t, j]; rp = np.floor(rp / lot) * lot
                if rp > 0:
                    pos[j] = dict(sh=rp / px, raw=raw, t=t, stop=raw - 3 * at, at=at, paid=rp, got=0., rp0=rp, risk=rp * 3 * at / raw, e0=e0, n=1, why="stop", cut=False, last=raw); cash -= rp; hr += rp * 3 * at / raw
            elif n > 1: keep.append((j, lvl, at, n - 1, q[4], sc))
        orders = keep
        for j in list(pos):
            p = pos[j]
            if np.isfinite(L[t, j]) and L[t, j] <= p["stop"] and not P["nosell"][t, j] and j not in sell:
                part.pop(j, None); sellp(j, t, min(p["stop"], O[t, j]) if t > p["t"] else p["stop"], 1)
        mv = sum(p["sh"] * Cf[t, j] for j, p in pos.items()); eq.append(cash + mv); nt[t - a] = mv / eq[-1]
        for j, p in pos.items():
            c = Cf[t, j]
            if j not in sell and (c < R["tr"][t, j] or c < ma[t, j] or t - p["t"] >= T - 1): sell[j] = "exit"
            if j in sell: continue
            if cut is not None and not p["cut"] and (cut[t] if cut.ndim == 1 else cut[t, j]) and (cutwhich == "all" or c < p["raw"]):
                p["cut"] = True
                if cutf == 1: sell[j] = "cut"
                else: part[j] = cutf
            elif pyr and not p["cut"] and p["n"] <= pmax and c >= p["last"] + pyr * 3 * p["at"] and tr[t, j] > p["raw"]: adds.append(j)
        sc = 1.0 if day is None else day[t]
        if ownvol is not None and len(eq) > ownvol[1]:
            z = np.asarray(eq[-ownvol[1] - 1:]); v = np.std(np.diff(z) / z[:-1]) * 243 ** .5; sc *= min(1., ownvol[0] / v) if v > 0 else 1.
        have = {x[0] for x in orders}
        orders += [(j, H[t, j] * (1 + tk[t, j]), a14[t, j], 2, 0 if key is None else key[t, j], sc * (1 if rs is None else rs[t, j])) for j in np.where(s[t])[0] if j not in pos and j not in have]
    last = b - 1
    for j in list(pos): p = pos[j]; p["why"] = "open"; sellp(j, last, Cf[last, j], 1)       # marked, net of a sale; equity already holds the mark
    e = pd.Series(eq, P["idx"][a:b]); e.attrs["expo"] = float(nt.mean())
    return e, pd.DataFrame(out, columns="in out j paid got r rk n why".split())


def summ(e, T, mask=None):
    d = stats(e, None, mask); w = T.r[T.r > 0]; l = T.r[T.r <= 0]; y = len(e) / 243
    return d | dict(mr=T.r.mean(), win=100 * len(w) / len(T), be=100 * -l.mean() / (w.mean() - l.mean()), n_yr=len(T) / y, rw=(T.r * T.rk).sum() / T.rk.sum(), tot=(T.r * T.rk / .01).sum() / y, expo=100 * e.attrs["expo"])


def setup(sealed=False, m=None):
    m = load(sealed) if m is None else m; f = feats(m); P = prep(m)
    return m, f, P
