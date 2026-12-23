"""Event book with risk-sized positions. Each filing opens one position (a new filing in the same stock extends it), sized to `risk` a day (notional = risk / the stock's 60-session volatility, at most `cap`), held H sessions, then closed at the close.
Hedge: IWM against each position's own trailing beta (or 1:1). Short pays borrow fee3; costs by size on real notional both ways; a held short drifts with its price and is cut back to its first size when it has doubled."""
from allbooks import *
IW = B["IWM"]
def spans(j, k, H):
    q = pd.DataFrame(dict(j=j, k=k)).sort_values(["j", "k"]); o = []; cur = None
    for a, b in zip(q.j.values, q.k.values):
        if cur and cur[0] == a and b <= cur[2]: cur[2] = b + H
        else: cur = [a, b, b + H]; o.append(cur)
    return np.array(o, int)
def beta(j, k, win=126):
    y = np.nan_to_num(np.array(R[max(0, k - win):k, j], "f8")).clip(-.3, .3); x = IW[max(0, k - win):k]; return float(np.clip((x @ y) / (x @ x) * .8 + .2 if len(x) > 40 else 1., .2, 2.2))
def sim(j, k, H=42, side=-1, risk=.0010, cap=.05, cost=1., borrow=1., hedge="beta", gmax=1.5, fee=None, delay=0, a0=A0):
    s = spans(np.asarray(j), np.asarray(k) + delay, H); ret = np.zeros(T + 1); gross = np.zeros(T + 1); hn = np.zeros(T + 1); br = np.zeros(T + 1); nn = np.zeros(T + 1); tn = np.zeros(T + 1); s = s[(s[:, 1] < T) & (s[:, 1] >= a0)]; out = []; s = s[np.argsort(s[:, 1], kind="stable")]
    for a, b, z in s:
        if b > LAST[a]: continue
        r = np.array(R[max(0, b - 60):b, a], "f8"); r = r[(r != 0) & np.isfinite(r)]; sd = max(r.std() if len(r) > 20 else .05, .012); w = min(cap, risk / sd); room = gmax - gross[b]
        if room <= .002: continue
        w = min(w, room); mc = float(np.nan_to_num(MC[b - 1, a])); c = float(side_cost(np.array([mc]))[0]) * cost; op = float(O[b, a]); q = np.array(R[b:min(z, T, LAST[a] + 1), a], "f8"); q = np.clip(np.nan_to_num(q), -.95, 3.)
        if SRC[a] == 0: q[np.abs(q) > 1.5] = 0
        if side < 0: q[q < -.8] = 0   # a one-day fall over 80% is mostly a payout the price table does not know (ELME 2026-01-08), never a gain here
        q[0] = np.clip(1 / op - 1, -.9, 3) if SRC[a] == 1 and np.isfinite(op) and .3 < op < 3 else 0.
        be = beta(a, b) if hedge == "beta" else 1.; n = w; f = np.array(fee[b:b + len(q), a], "f8") if fee is not None and side < 0 else np.zeros(len(q)); f = f + (.015 if SRC[a] == 0 and side < 0 else 0)   # dividends of SEC-priced names are missing: charge an average yield
        p = np.zeros(len(q)); g = np.zeros(len(q)); tot = 0.
        for i, x in enumerate(q):
            g[i] = n; p[i] = side * n * x - n * f[i] / 252 * borrow; n *= 1 + x
            if n > 2 * w: p[i] -= (n - w) * c; tn[b + i] += n - w; n = w
        p[0] -= w * c; e_ = len(q) - 1; dead = b + len(q) - 1 == LAST[a] and LAST[a] < T - 1; p[e_] -= n * c * (0 if dead else 1)
        if side > 0 and dead and END[a] == 2: p[e_] -= .5 * n
        t = np.arange(b, b + len(q)); ret[t] += p; gross[t] += g; hn[t] += g * be; br[t] += g * f / 252 * borrow; nn[t] += 1; tn[b] += w; tn[b + e_] += n; out.append((a, b, len(q), w, p.sum() - side * 0, sd, (side * -1) * (g * be * IW[t]).sum() * -1 if False else (-side) * (g[1:] * be * IW[t[1:]]).sum()))
    h = hn[:T]; hh = np.r_[0, h[:-1]]; held = np.minimum(h, hh); ret = ret[:T] - side * held * IW - np.abs(np.diff(np.r_[0, h])) * .0002 * cost   # the hedge of a new position starts at that day's close
    t = np.arange(a0, T); return dict(ret=ret[t], t=t, gross=gross[t], n=nn[t], borrow=br[t], hedge=hn[t], turn=tn[t], trades=pd.DataFrame(out, columns=["j", "k", "days", "w", "pnl", "sd", "hpnl"]))
if __name__ == "__main__":
    OO, F3 = sets(); Z = {}; e, t = events(); e["f2"] = F3[e.k.values, e.j.values]
    fx = lambda *ty: e.loc[np.unique(t.o[t.ty.isin(ty)].values)]
    X = {"rules t3 m30": OO["rules t3 m30"], "rules t4 m20": OO["rules t4 m20"], "both": OO["both"], "trees 0.01": OO["trees 0.01"], "fixed sellers": fx("8-K 3.02+1.01 not 2.03", "8-K 2.01+3.02"), "fixed sellers+NT": fx("8-K 3.02+1.01 not 2.03", "8-K 2.01+3.02", "form NT", "says namechg")}
    for nm, p in X.items():
        for cp in (.03, 9.):
            q = p[p.f2 < cp]
            for H_ in (42, 63) if cp == .03 else (42,):
                for lab, kw in (("", {}), ("1:1", dict(hedge="one"))) if H_ == 42 else (("", {}),):
                    S = sim(q.j.values, q.k.values, H_, fee=F3, **kw); C = sim(q.j.values, q.k.values, H_, fee=F3, cost=2., borrow=2., **kw); Z[f"{nm}|{cp}|{H_}|{lab}"] = S["ret"]
                    print(stats(S["ret"], S["t"], f"{nm}|{cp}|{H_}|{lab}")[0], f"| n {S['n'].mean():.0f} g {S['gross'].mean():.2f} h {S['hedge'].mean():.2f} b {25200 * S['borrow'].mean():.1f} c2 {stats(C['ret'], C['t'])[1]['cagr']:.1f}", flush=True)
    np.savez(W / "sim2.npz", **Z)
