"""One account. Shorts are held as shares, a third covered at the close of session 5, 10, 21; XBI bought against each at the opening and sold in step; nothing is resized for free."""
from core import *
_f = {}
def fee_col(j):
    if j not in _f: _f[j] = np.nan_to_num(np.array(FEE[:, j], "f8"), nan=.10)
    return _f[j]
def spread(e):
    g = np.clip(((np.log10(e.mc.values) - 7.5) * 4).astype(int), 0, 14); m = np.nan_to_num(HSM[e.k.values - 1, g], nan=.01); return np.clip(np.fmax(e.hs.values, m), .0005, .10)
def run(e, holds=(5, 10, 21), mult=1., hedge=True, slip=0., feemult=1., entry="open", trades=False, xc=.0005, start=None):
    """e: j k size hs oc (open/close of session k). Returns daily returns of the account (before interest on cash) and the trades"""
    e = e.sort_values(["k", "j"]).reset_index(drop=True); hs = spread(e); r = np.zeros(T); E_ = np.ones(T + 1); L = []; by = e.groupby("k").indices; out = []; gross = np.zeros(T); xr = np.r_[0, XC[1:] / XC[:-1] - 1]
    t0 = e.k.min()
    for t in range(t0, T):
        pnl = 0.
        for x in L:   # carried positions; x: 0 row, 1 short value at last close, 2 hedge value, 3 weight units left, 4 entry k, 5 pnl, 6 j, 7 start notional
            w = S(x[6]); rt = w["r"][t] if t <= LS[x[6]] else 0.; g = -x[1] * rt - x[1] * fee_col(x[6])[t - 1] * feemult / 252; x[1] *= 1 + rt; h = x[2] * xr[t]; x[2] *= 1 + xr[t]; pnl += g + h; x[5] += g + h; x[8] += g
        for i in by.get(t, ()):
            j = e.j[i]; n = e["size"][i] * E_[t]; oc = e.oc[i] if entry == "open" else 1.; n_ = n * (1 - slip)
            v = n / oc; c = n * hs[i] * mult; g = n_ - v - c; hv = n / XO[t] if entry == "open" else n; h = (hv - n - n * xc * mult) if hedge else 0.
            pnl += g + h; L.append([i, v, hv if hedge else 0., 3, t, g + h, j, n, g])
        keep = []
        for x in L:
            age = t - x[4] + 1; w = S(x[6]); dead = t >= LS[x[6]]; due = sum(age >= h for h in holds); left = x[3]
            tgt = 0 if dead else len(holds) - due
            if tgt < left and (dead or w["pr"][t]):
                f = 1 - tgt / left; c = x[1] * f * hs[x[0]] * mult * (0 if dead and t < T - 1 and END[x[6]] == 1 else 1) + x[2] * f * xc * mult; pnl -= c; x[5] -= c; x[8] -= x[1] * f * hs[x[0]] * mult; x[1] *= 1 - f; x[2] *= 1 - f; x[3] = tgt
            if x[3] > 0: keep.append(x)
            else: out.append((x[0], x[5] / x[7], x[8] / x[7], t))
        L = keep; r[t] = pnl / E_[t]; E_[t + 1] = E_[t] + pnl; gross[t] = sum(x[1] for x in L) / E_[t + 1]
    o = pd.DataFrame(out, columns=["i", "ret", "short", "out"]).set_index("i"); return r[t0:], e.join(o), t0, gross[t0:]
def stat(r, t0):
    d = days[t0:t0 + len(r)]; y = d.astype("datetime64[Y]").astype(int) + 1970; c = np.cumprod(1 + r); n = len(r) / 252; pk = np.maximum.accumulate(np.r_[1, c]); dd = (np.r_[1, c] / pk - 1).min()
    return dict(cagr=100 * (c[-1] ** (1 / n) - 1), sharpe=r.mean() / r.std() * np.sqrt(252), dd=-100 * dd, yrs=" ".join(f"{int(q)%100}:{100*(np.prod(1+r[y==q])-1):.0f}" for q in np.unique(y)))
def show(nm, res): s = stat(res[0], res[2]); t = res[1].ret.dropna(); print(f"{nm:34s} {s['cagr']:5.1f}% Sh {s['sharpe']:.2f} dd {s['dd']:.0f}% n {len(t)} mean {100*t.mean():.1f}% win {100*(t>0).mean():.0f}% | {s['yrs']}", flush=True); return s
