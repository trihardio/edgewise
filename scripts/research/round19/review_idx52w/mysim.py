"""Own simulator of the 'Leaders Book' written from the claim text only. Decide at close t, trade at open t+1."""
import pathlib, numpy as np, pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as sw
ME = pathlib.Path(__file__).parent
z = np.load(ME / "data/panel.npz", allow_pickle=True)
days = pd.to_datetime(z["days"]); names = z["names"]; T = z["traded"]; alive = z["alive"]; src = z["src"]
O, H, L, C, val, adj, VW = (z[k].astype(np.float64) for k in ["O", "H", "L", "C", "val", "adj", "vwap"])
n0 = int((days < "2020-01-02").sum()); nd, ns = C.shape
# impossible one-day jumps before the exchange data (daily limits are at most 35%): rebase history before the jump
with np.errstate(all="ignore"):
    r = C[1:n0 + 1] / C[:n0] - 1; g = np.where((r > .36) | (r < -.36), 1 + r, 1.0)
    k = np.ones((n0, ns)); k[:] = np.cumprod(g[::-1], 0)[::-1]
    for a in (O, H, L, C, adj): a[:n0] *= k
    NBAD = int((g != 1).sum())
    # quoted price before 2020 is Yahoo's split-adjusted close, not the dividend-adjusted one (ticks, lots, the Rp 60 floor)
    q = z["craw"].astype(float); adj[:n0] = np.where(q > 0, C[:n0] / q, adj[:n0])
with np.errstate(all="ignore"):
    H = np.fmax(H, C); L = np.fmin(L, C); O = np.clip(np.where(np.isfinite(O) & (O > 0), O, C), L, H)
def roll(a, n, f):
    out = np.full_like(a, np.nan)
    for i in range(0, ns, 100): out[n - 1:, i:i + 100] = f(sw(a[:, i:i + 100], n, 0), -1)
    return out
def mean(a, n):
    x = pd.DataFrame(a); return x.rolling(n, min_periods=n).mean().to_numpy()
with np.errstate(all="ignore"):
    ret = np.full_like(C, np.nan); ret[1:] = C[1:] / C[:-1] - 1
    pc = np.vstack([np.full(ns, np.nan), C[:-1]])
    tr = np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc)))
    ew = lambda n: pd.DataFrame(tr).ewm(alpha=1 / n, min_periods=n, ignore_na=True).mean().to_numpy(float)
    A14, A22 = ew(14), ew(22)                           # Wilder's ATR
    s50, s100, s200, V20, TR20 = mean(C, 50), mean(C, 100), mean(C, 200), mean(val, 20), mean(T.astype(float), 20)
    hc250, hc22 = roll(C, 250, np.max), roll(C, 22, np.max)
    sd = pd.DataFrame(ret).rolling(250, min_periods=250).std().to_numpy()
    mom = np.full_like(C, np.nan); mom[252:] = C[252:] / C[:-252] - 1
    str_ = mom / np.where(sd > 1e-5, sd, np.nan)
    r5 = np.full_like(C, np.nan); r5[5:] = C[5:] / C[:-5] - 1
    PX = C / adj                                        # rupiah price as quoted (Yahoo split-adjusted before 2020)
    age = np.cumsum(np.isfinite(C), 0)
    live = np.isfinite(C) & (TR20 > 0)
    uni = (V20 >= 1e9) & (PX >= 60) & (TR20 >= .9) & (age >= 60) & T
    breadth = np.where(live & np.isfinite(s50), C > s50, False).sum(1) / np.maximum((live & np.isfinite(s50)).sum(1), 1)
    prk = pd.DataFrame(np.where(uni, str_, np.nan)).rank(axis=1, pct=True).to_numpy()
def tick(p): return 1. if p < 200 else 2. if p < 500 else 5. if p < 2000 else 10. if p < 5000 else 25.
def ara(p): return .35 if p <= 200 else .25 if p <= 5000 else .20
def arb(d, p):
    if d < 20200313 or 20230904 <= d < 20250408: return ara(p) if d >= 20090119 else .10 if d >= 20081013 else .30
    return .07 if d < 20230605 or d >= 20261019 else .15
DI = (days.year * 10000 + days.month * 100 + days.day).to_numpy()
def run(slots=10, pct=.90, gate=.40, trail=2.5, stopk=5., hi=.95, r5max=.20, pyr=0, cap=.40, eq0=1e8, liq=.05, cost=1., start="2010-12-30",
        fill="open", exitma=s100, excl=None, delay=0, trades=None, sel=None, end=None, strict=True, grow=False, gate_ser=None):
    ent = uni & (prk >= pct) & (s50 > s200) & (C > s50) & (C >= hi * hc250) & (r5 < r5max) & (breadth > gate)[:, None] if sel is None else sel
    if excl is not None: ent = ent & ~excl
    PO = O if fill == "open" else np.where(np.isfinite(VW) & T, VW, O)
    stopline = hc22 - trail * A22
    i0 = int(np.searchsorted(days, pd.Timestamp(start))); i1 = nd if end is None else int(np.searchsorted(days, pd.Timestamp(end)))
    cash = eq0; pos = {}; eqs = np.empty(i1 - i0); eqs[0] = eq0; eq = eq0; inv = np.zeros(i1 - i0)
    fb, fs = .0015 * cost, .0025 * cost
    def sell(j, p, t):
        nonlocal cash
        q = p / adj[t, j]; net = max(p - cost * tick(q) * adj[t, j], p * .5) * (1 - fs); x = pos.pop(j); cash += x["n"] * net
        if trades is not None: trades.append((days[x["t"]], days[t], names[j], x["n"] * net / x["cost"] - 1, x["n"] * net - x["cost"], x["cost"] / x["eq"]))
    for t in range(i0 + 1, i1):
        u = t - 1 - delay; d = DI[t]
        # 1. sells at the open decided on last close
        for j in list(pos):
            x = pos[j]
            if x["out"] and T[t, j]:
                ref = C[t - 1, j]; lim = ref * (1 - arb(d, ref / adj[t, j]))
                p = PO[t, j]
                if (H[t, j] == L[t, j] and p < ref) or (strict and O[t, j] <= lim * 1.002): continue
                sell(j, p, t)
            elif not alive[t:, j].any(): sell(j, C[t, j] * .5 if np.isfinite(C[t, j]) else x["last"] * .5, t)   # gone from the exchange: half
        # 2. buys and add-ons
        buys = [(j, 1 / slots, True) for j in ()]
        want = [(j, .5 / slots) for j in pos if pos[j]["add"] and not pos[j]["out"]]
        free = slots - len(pos)
        if free > 0:
            e = np.flatnonzero(ent[u]); e = e[np.argsort(-str_[u, e], kind="stable")]
            want += [(j, 1 / slots) for j in [j for j in e if j not in pos][:free]]
        for j, w in want:
            if not T[t, j]: continue
            ref = C[t - 1, j]; a = adj[t, j]
            if O[t, j] >= ref * (1 + ara(ref / a)) * .985 or (H[t, j] == L[t, j] and O[t, j] > ref * 1.05): continue
            p = PO[t, j] + cost * tick(PO[t, j] / a) * a
            zz = 1. if grow else eq / eq0                            # judge lots and volume at a constant account
            b = min(w * eq, liq * V20[u, j] * zz, cash / (1 + fb))
            if j in pos: b = min(b, cap * eq - pos[j]["n"] * C[t - 1, j])
            lots = int(b / (p / a * 100 * zz)) if b > 0 else 0
            if lots < 1: continue
            n = lots * 100 * zz / a; c = n * p * (1 + fb); cash -= c   # n counts shares in adjusted units
            if j in pos:
                x = pos[j]; x["n"] += n; x["cost"] += c; x["add"] = False; x["done"] = True; x["stop"] = max(x["stop"], x["px"])
            else:
                pos[j] = dict(n=n, px=p, stop=p - stopk * A14[u, j], trig=p + stopk * A14[u, j], out=False, add=False, done=not pyr, t=t, cost=c, eq=eq, last=p)
        # 3. intraday stop
        for j in list(pos):
            x = pos[j]
            if T[t, j] and L[t, j] <= x["stop"] and x["t"] <= t:
                ref = C[t - 1, j]; lim = ref * (1 - arb(d, ref / adj[t, j]))
                if H[t, j] == L[t, j] and C[t, j] < ref: x["out"] = True; continue
                p = min(x["stop"], PO[t, j] if x["t"] < t else x["stop"]); p = max(p, L[t, j])
                if strict and p <= lim * 1.002: x["out"] = True; continue
                sell(j, p, t)
        # 4. decisions at the close
        eq = cash
        for j, x in pos.items():
            if np.isfinite(C[t, j]): x["last"] = C[t, j]
            eq += x["n"] * x["last"]
            if T[t, j] and (C[t, j] < stopline[t, j] or C[t, j] < exitma[t, j]): x["out"] = True
            if not x["done"] and not x["add"] and C[t, j] >= x["trig"]: x["add"] = True
        eqs[t - i0] = eq; inv[t - i0] = 1 - cash / eq
    s = pd.Series(eqs, index=days[i0:i1]).pct_change().dropna(); s.attrs["inv"] = float(inv[1:].mean()); return s
def stat(s):
    e = (1 + s).cumprod(); n = len(s) / 242.
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 1), sharpe=round(s.mean() / s.std() * 242 ** .5, 2), dd=round(100 * (e / np.maximum(e.cummax(), 1) - 1).min(), 1))
def years(s): return ((1 + s).groupby(s.index.year).prod().sub(1) * 100).round(0).astype(int).to_dict()
