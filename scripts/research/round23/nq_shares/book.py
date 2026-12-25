"""The day book in whole shares, order by order.

One net order book per fund for band + fade, a separate stop order for the opening range, one night position. Weights: system.chain on the funds' own past.
Costs of an order of n shares: commission(n) + n x (half spread + slip) + on sales the SEC fee and FINRA's fee. `scale` replays every day at today's share price, so that an account size means what it means now.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from pathlib import Path
import shares, lib, nb, system
from shares import KEEP, TAF, sec

free = lambda n: 0.0 if n == 0 else 0.0
ib = lambda n: 0.0 if n == 0 else max(.35, .0035 * n) + .0032 * n          # IBKR Pro tiered: $0.0035 a share, $0.35 an order, exchange and clearing fees for taking
ibfix = lambda n: 0.0 if n == 0 else max(1.0, .005 * n)
DAYK, NIGHTK = ("band", "fade", "orb"), ("night",)
TODAY = {"NQ": 680.0, "ES": 740.0}                                          # QQQ, SPY on 24 December 2026
MINI = {"NQ": 280.4 / 680.84, "ES": 87.07 / 740.23}                       # QQQM and SPYM against them


def parts(p, lag=0, votes_end=77):
    """What each piece wants to hold: fractions of the account before the January weights. Same arithmetic as round 22's book.py."""
    noise = p.sig[:, -1]; z = np.r_[np.nan, (p.x[:, -1] / p.Cp - 1)[:-1]] / noise
    band = np.mean([nb.path(p, offset=o, mult=m, exit="vwap", last_entry=360) for o in system.OFF for m in system.M], 0)
    for _ in range(lag): band = np.c_[np.zeros(len(band)), band[:, :-1]]                 # orders `lag` bars late
    if lag: band[:, 77] = 0
    w = np.where(z > -1, 1., np.where(z > -1.5, .5, 0.)) * ~np.isnan(z); f = ((z < -1.5) & (p.gap < 0)) * 1.
    v = np.mean([np.r_[False, (p.x[:, votes_end] < p.x[:, votes_end - m // 5])[:-1]] for m in system.WIN], 0) * p.g.after_full
    s = np.sign(p.x[:, 0] - p.O); h, l = p.hi[:, 0], p.lo[:, 0]; s = ((np.abs(p.x[:, 0] - p.O) / (h - l) >= .25) & (s != 0)) * s
    e, stop, ex, done = p.fill[:, 1 + lag], np.where(s > 0, l, h), p.fill[:, 78].copy(), np.zeros(len(s), bool)
    for j in range(1 + lag, 78):
        hit = ~done & (((s > 0) & (p.lo[:, j] <= stop)) | ((s < 0) & (p.hi[:, j] >= stop)))
        ex = np.where(hit, np.where(s > 0, np.minimum(stop, p.fill[:, j]), np.maximum(stop, p.fill[:, j])), ex); done |= hit
    return dict(band=band * w[:, None], fade=-band * f[:, None], night=v, orb=s, orb_in=e, orb_out=ex, fill=p.fill, O=p.O, days=p.days, e16=np.r_[np.nan, (p.fill[:, 78] if votes_end == 77 else p.moc)[:-1]], div=p.div)


def simulate(q, ws, E0, lev=1., com=free, half=.01, half_night=.02, first="2020-01-01", last=None, theta=0., scale=None, unit=1., mult=1., use=("day", "night"), fixed=False, night_lev=None, detail=False):
    """half: cents a share paid on every day-time order (half spread + slip), half_night at 16:00 and 09:30. theta: smallest change worth an order, as a share of the account. unit: price of the traded fund against QQQ/SPY."""
    ks = list(q); days = q[ks[0]]["days"]; ok = (days >= first) & ((days <= last) if last else True); fee = sec(days); nl = lev if night_lev is None else night_lev
    at = {k: pd.Series(np.arange(len(q[k]["days"])), q[k]["days"]).reindex(days).to_numpy() for k in ks}
    eq = E0; out = []; orders = 0; fees = 0.; D = dict(gross=[], cost=[])
    for i in np.flatnonzero(ok):
        base = E0 if fixed else eq; pnl = cst = 0.; w = ws[days[i].year]
        for k in ks:
            if np.isnan(at[k][i]): continue
            a = q[k]; j = int(at[k][i]); u = unit[k] if isinstance(unit, dict) else unit
            c = (scale[k] / a["O"][j] if scale else 1.) * u; O = a["O"][j] * c; fl = a["fill"][j] * c; U = base / O
            def pay(n, px, sell, h):
                nonlocal orders
                if n == 0: return 0.
                orders += 1; return mult * (com(n) + n * h + (n * px * fee[i] + n * TAF if sell else 0.))
            if "day" in use:
                tgt = lev * (w[f"{k}.band"] * a["band"][j] + w[f"{k}.fade"] * a["fade"][j]) * U; pos = 0; t = np.round(tgt)
                for b in range(77):
                    x = t[b]
                    if x != pos and (x == 0 or abs(x - pos) >= theta * U):
                        n = abs(x - pos); cst += pay(n, fl[b + 1], x < pos, half); pnl += (x - pos) * (fl[78] - fl[b + 1]); pos = x
                if pos: cst += pay(abs(pos), fl[78], pos > 0, half)
                n = np.round(lev * w[f"{k}.orb"] * a["orb"][j] * U) if f"{k}.orb" in w.index else 0.
                if n and abs(n) >= theta * U: pnl += n * (a["orb_out"][j] - a["orb_in"][j]) * c; cst += pay(abs(n), O, n < 0, half) + pay(abs(n), O, n > 0, half)
            if "night" in use:
                n = np.round(nl * w[f"{k}.night"] * a["night"][j] * U)
                if n and n >= theta * U: pnl += n * (a["O"][j] + KEEP * a["div"][j] - a["e16"][j]) * c; cst += pay(n, O, False, half_night) + pay(n, O, True, half_night)
        eq += pnl - cst; out.append((pnl - cst) / base); fees += cst / base; D["gross"].append(pnl / base); D["cost"].append(cst / base)
    r = pd.Series(out, days[ok]); r.attrs = dict(orders=orders / len(r), cost_bp=fees / len(r) * 1e4)
    return (r, pd.DataFrame(D, days[ok])) if detail else r


def weights(ps, names=None, cost=None):
    """January weights from the funds' own earlier years. Streams are charged one cent a side plus the SEC fee."""
    R = {}
    for t, p in ps.items():
        p.g.cost = .01 + p.O * sec(p.days) / 2 if cost is None else cost
        for k, (g, c) in pieces_v(p).items(): R[f"{t}.{k}"] = g - c
    R = pd.DataFrame(R).fillna(0); r, ws = system.chain(R, use=names or [f"{t}.{k}" for t in ps for k in ("band", "fade", "night", "orb")]); return R, r, ws


def pieces_v(p):
    return system.pieces(p)


def show(n, r):
    s = lib.stats(r); print(f"{n:34s} {s['cagr']:5.1f}% SR {s['sharpe']:.2f} dd {s['dd']:.1f} | 23-26 {lib.stats(r['2023':])['cagr']:.1f}% {lib.stats(r['2023':])['sharpe']:.2f} | orders/day {r.attrs.get('orders', np.nan):.1f} cost bp {r.attrs.get('cost_bp', np.nan):.2f} | {lib.by_year(r)}", flush=True)


if __name__ == "__main__":
    ps = {t: shares.market(t) for t in shares.TAGS if (shares.D / f"grid_{shares.TAGS[t]}.npz").exists()}
    R, r, ws = weights(ps); print(ws.to_string()); show("chain, fractions", r)
    q = {t: parts(p) for t, p in ps.items()}
    for E in (1e6, 1e5, 25e3, 1e4, 5e3, 2e3):
        show(f"free {E:,.0f} today's price", simulate(q, ws, E, scale=TODAY, fixed=True))
        show(f"ib   {E:,.0f} today's price", simulate(q, ws, E, com=ib, scale=TODAY, fixed=True))
