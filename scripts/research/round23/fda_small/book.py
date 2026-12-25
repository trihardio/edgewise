"""Event book. Each event opens one position at its fill (events table of ev.study), side -1 short or +1 long, first size w of equity, no top-up, closed at the close of the H-th session. Shares stay fixed, so a short that rises gets larger.
Costs each side: charged half-spread + 5 bp; short pays the model's borrow fee (the higher of the evening before and two sessions after the news), 0.5% a year at least; hedge the same first notional in XBI or IWM, 2 bp a side."""
from ev import *
D0 = int(np.searchsorted(yr, 2012)); BILL = None
def path(j, ent, op, H):
    r = np.nan_to_num(col("R", j)); L = LS[j]; r[L + 1:] = 0
    if SRC[j] == 0: r[np.abs(r) > 5] = 0
    if END[j] == 2 and L < T - 1 and not EOK[j]: r[L + 1] = -.5
    z = min(ent + H - (1 if op else 0), T - 1); z = min(z, L + 1) if END[j] else z; x = r[ent:z + 1].copy(); o = float(col("O", j)[ent]) if op else np.nan
    x[0] = 1 / o - 1 if op else 0.; return x
_p = {}
def sim(e, H=21, side=-1, w=.05, cost=1., borrow=1., hedge="XBI", gmax=1.5, slots=99, stop=None, risk=None, cap=.1):
    ret = np.zeros(T); g = np.zeros(T); n_ = np.zeros(T); hr = XR if hedge == "XBI" else B["IWM"]; out = []; held = {}
    for i, a in e.sort_values(["ent", "j"]).iterrows():
        j, b, op = int(a.j), int(a.ent), int(a.op)
        if held.get(j, -1) >= b: continue
        ww = min(cap, risk / max(a.sd if np.isfinite(a.sd) else .06, .02)) if risk else w
        room = gmax - g[b]
        if n_[b] >= slots or room < ww / 2: continue
        ww = min(ww, room); key = (j, b, op, H); x = _p.get(key); x = _p.setdefault(key, path(j, b, op, H)) if x is None else x; x = np.maximum(x, -.99); m = np.cumprod(1 + x); end = len(x)
        if stop:   # leaves at the close of the first day that ends beyond the stop
            u = np.flatnonzero(side * (m - 1) < -stop); end = u[0] + 1 if len(u) else end
        x, m = x[:end], m[:end]; n = ww * np.r_[1, m[:-1]]; p = side * n * x; t = np.arange(b, b + end); f = max(np.nanmax([a.fee, FEE[min(b + 2, T - 1), j]]), .005) if side < 0 else 0.; p -= n * f / 252 * borrow * (side < 0)
        c = (a.hs + .0005) * cost; p[0] -= ww * c; p[-1] -= ww * m[-1] * c
        if hedge: h = ww * np.cumprod(1 + np.r_[0, hr[t[1:]]]); q = np.r_[ww * ((1 / XO[b] - 1) if hedge == "XBI" and op else 0), h[:-1] * hr[t[1:]]]; p -= side * q; p[0] -= ww * 2e-4 * cost; p[-1] -= ww * 2e-4 * cost
        ret[t] += p; g[t] += n; n_[t] += 1; held[j] = b + end - 1; out.append((j, b, a.ent, end, ww, p.sum() / ww, side * (m[-1] - 1), f, a.gap))
    return dict(ret=ret, g=g, n=n_, tr=pd.DataFrame(out, columns=["j", "k", "ent", "days", "w", "net", "raw", "fee", "gap"]))
def stats(r, a=None, b=None):
    a = D0 if a is None else a; x = r[a:b]; eq = np.cumprod(1 + x); y = len(x) / 252; dd = 1 - (eq / np.maximum.accumulate(np.r_[1, eq])[1:]).min(); return dict(cagr=100 * (eq[-1] ** (1 / y) - 1), sh=x.mean() / (x.std() + 1e-12) * 252 ** .5, dd=100 * dd)
def years(r, a=None): a = D0 if a is None else a; return " ".join(f"{100 * (np.prod(1 + r[(yr == u) & (np.arange(T) >= a)]) - 1):.0f}" for u in range(yr[a], 2027))
def show(nm, S, S2=None, a=None):
    s = stats(S["ret"], a); t = S["tr"]; t = t[t.k >= (D0 if a is None else a)]; m, tt, _ = cm(t.net, t.k); print(f"{nm[:46]:46s} {s['cagr']:5.1f}% sh {s['sh']:.2f} dd {s['dd']:.0f} | 2x {stats(S2['ret'], a)['cagr'] if S2 else np.nan:5.1f} | n {len(t)} net {100 * m:+.1f}% (t {tt:.1f}) win {100 * (t.net > 0).mean():.0f} fee {100 * t.fee.mean():.0f} g {S['g'][a or D0:].mean():.2f} | {years(S['ret'], a)}", flush=True)
