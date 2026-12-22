"""Trade-by-trade simulator with a first target sold in part and a runner. Same fill model as sim.py. Entries: next open, or v10's buy
stop (one tick over the signal high, live 2 sessions, filled at the level or the open if higher)."""
from sig import *
from v10 import v10_signals


def fills_open(P, S, a, b):
    t, j = np.where(S); t0, t1 = P["idx"].searchsorted(pd.Timestamp(a)), P["idx"].searchsorted(pd.Timestamp(b)); q = (t >= t0) & (t + 1 < t1); t, j = t[q], j[q]
    ok = np.isfinite(P["O"][t + 1, j]) & ~P["ara"][t + 1, j]; t, j = t[ok], j[ok]
    return sorted(zip(j, t, t + 1, P["O"][t + 1, j], P["a14"][t, j] * P["Cf"][t, j]))


def fills_stop(P, S, a, b, a14, live=2):
    t0, t1 = P["idx"].searchsorted(pd.Timestamp(a)), P["idx"].searchsorted(pd.Timestamp(b)); out = []
    for t, j in zip(*np.where(S)):
        if t < t0: continue
        lvl = P["H"][t, j] * (1 + P["tick"][t, j])
        for e in range(t + 1, min(t + 1 + live, t1)):
            if np.isfinite(P["O"][e, j]) and P["H"][e, j] >= lvl and not P["ara"][e, j]: out.append((j, t, e, max(P["O"][e, j], lvl), a14[t, j])); break
    return sorted(out)


def run(P, F, sl=3., f1=0., tp1=None, tp1p=None, be1=True, tp2=None, trail=None, exitm=None, T=60, k=1.0, buystop=True, legs=False):
    """sl, tp1, tp2 in ATR (absolute, at the signal); tp1p = fraction of price instead; f1 = share sold at the first target; be1 = the
    stop of the rest goes to the full cost (fees and ticks included); trail / exitm: arrays, close under trail or exitm True -> next open."""
    O, H, L, Cf, tk, ns, cp = (P[x] for x in ("O", "H", "L", "Cf", "tick", "nosell", "copy")); n = len(O); out = []; lj, lx = -1, -1
    for j, t, e, raw, at in F:
        if j == lj and t < lx: continue
        cost = raw * (1 + k * tk[e, j]) * (1 + k * BUY_FEE); be0 = raw * (1 + 2 * tk[e, j]) * (1 + BUY_FEE) * (1 + SELL_FEE); stop = raw - sl * at if sl else 0.
        t1p = raw * (1 + tp1p) if tp1p else raw + tp1 * at if tp1 else np.inf; t2p = raw + tp2 * at if tp2 else np.inf
        left, got, hit1, out_next, x, why = 1.0, 0.0, False, False, e, "end"
        net = lambda px, c: px * (1 - k * tk[c, j]) * (1 - k * SELL_FEE)
        c = e
        while True:
            if c >= n: got += left * net(Cf[n - 1, j], n - 1); x = n - 1; break
            if np.isfinite(O[c, j]):
                if out_next and not ns[c, j]: got += left * net(O[c, j], c); x = c; why = out_next; break
                if L[c, j] <= stop and (c > e or buystop or not cp[c, j]):
                    if ns[c, j]: out_next = out_next or "stop"
                    else: got += left * net(min(stop, O[c, j]) if c > e else stop, c); x = c; why = "be" if hit1 else "stop"; break
                if c > e and not hit1 and H[c, j] >= t1p * (1 + tk[c, j]):
                    q = f1 if f1 < 1 else 1.0; got += q * net(max(t1p, O[c, j]), c); left -= q; hit1 = True
                    if left <= 1e-9: x = c; why = "tp"; break
                    if be1: stop = max(stop, be0)
                if c > e and H[c, j] >= t2p * (1 + tk[c, j]): got += left * net(max(t2p, O[c, j]), c); x = c; why = "tp2"; break
            if not out_next:
                if trail is not None and Cf[c, j] < trail[c, j]: out_next = "trail"
                elif exitm is not None and exitm[c, j]: out_next = "exit"
                elif c - e >= T - 1: out_next = "time"
            c += 1
        out.append((t, j, e, x, why, 100 * (got / cost - 1), 100 * at / raw, hit1)); lj, lx = j, x
    d = pd.DataFrame(out, columns="t j e x why pct atr hit1".split()); d["day"] = P["idx"][d.e]; d["days"] = d.x - d.e; return d


def line2(name, P, F, years=15.0, log=True, **kw):
    d, d2 = run(P, F, **kw), run(P, F, k=2.0, **kw); o = odd(d.day); z = dict(name=name)
    for tag, q in (("o", d[o]), ("e", d[~o])): x = summ(q, years / 2); z |= {f"{c}_{tag}": x.get(c, np.nan) for c in ("yr", "win", "be", "net", "p5")}
    x = summ(d, years); z |= {c: x[c] for c in ("n", "yr", "win", "be", "net", "med", "p5", "aw", "al", "days")}; z["net2x"] = d2.pct.mean(); z["o2x"] = d2.pct[odd(d2.day)].mean(); z["p5m"] = boot(d, "m")
    if log: logv(z, kw)
    return z, d
