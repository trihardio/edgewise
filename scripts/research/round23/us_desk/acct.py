"""One US account, every position a lot in the same pot (nothing refilled at night). Sleeves: Filing Drift (all its versions as lots), an IWM short, Report Day, Overlooked Results, Leveraged Engine A, bills.
Order of money on a day: positions held, new Filing Drift lots, Overlooked Results, Report Day, then Engine A gets what is left. Position sizes are set from last evening's equity; lots are never resized."""
import sys, ctypes, numpy as np, pandas as pd, warnings; from pathlib import Path
warnings.simplefilter("ignore"); H = Path(__file__).resolve().parent; z = np.load(H / "data/acct.npz"); days, IWM, IWO, SPY, TB = (z[k] for k in ("days", "iwm", "iwo", "spy", "TB")); T = len(days); yr = days.astype("datetime64[Y]").astype(int) + 1970; S0 = int(np.searchsorted(days, np.datetime64("2014-01-01")))
R, C, I, EO, HC, SC, MC, AGE = (z[k] for k in ("R", "c", "i", "eo", "hc", "sc", "mc", "age")); EW, EON, EID = z["eW"].astype("f8"), z["eON"].astype("f8"), z["eID"].astype("f8")
OR_ = dict(np.load(H / "data/or.npz")) if (H / "data/or.npz").exists() else None; KF, NF = len(I), R.shape[1]
if OR_: R = np.concatenate([R, OR_["R"]], 1); C = np.r_[C, NF + np.arange(len(OR_["i"]))]; I = np.r_[I, OR_["i"]]; EO = np.r_[EO, np.full(len(OR_["i"]), np.nan)]; HC = np.r_[HC, OR_["hc"]]; SC = np.r_[SC, OR_["sc"] - 2]; MC = np.r_[MC, np.full(len(OR_["i"]), -1.)]; AGE = np.r_[AGE, np.full(len(OR_["i"]), -1)]; NAME = np.r_[np.load(H / "data/acct.npz")["J"][C[:KF]], OR_["j"]]
BANDS = ((5e7, 3e8), (3e8, 2e9), (5e7, 2e9)); VER = [(b, c, h, n) for b in range(3) for c in (.97, .98, .99) for h in (10, 21, 42) for n in (10, 20)]; SIMPLE = VER.index((0, .98, 21, 20))
_cs = lambda x: np.cumsum(np.log1p(x)); _g = _cs(IWM) - _cs(SPY); _lv = np.exp(_cs(IWM)); _ma = pd.Series(_lv).rolling(200).mean().values
SIG = np.array([np.ones(T)] + [np.r_[np.zeros(w), (_g[w:] < _g[:-w]) * 1.] for w in (21, 63, 126)] + [(_lv < _ma) * 1.])  # known at the close of the day; used the next day
def stats(r, a="2016-01-01", e="2027-01-01", tb=TB):
    m = (days >= np.datetime64(a)) & (days < np.datetime64(e)) & (days <= np.datetime64("2026-12-22")); x, y = r[m], yr[m]; c = np.cumprod(1 + x); n = len(x) / 252; by = {int(q): 100 * (np.prod(1 + x[y == q]) - 1) for q in np.unique(y)}; ex = x - tb[m]
    b = max(by, key=by.get); wo = np.prod(1 + x[y != b]) ** (252 / (y != b).sum()) - 1
    return dict(cagr=100 * (c[-1] ** (1 / n) - 1), sharpe=x.mean() / x.std() * 252 ** .5, sx=ex.mean() / ex.std() * 252 ** .5, dd=100 * (1 - c / np.maximum.accumulate(np.r_[1, c])[1:]).max(), wo=100 * wo, by=by, vol=100 * x.std() * 252 ** .5)
def show(n, r, **k): s = stats(r, **k); print(f"{n:52s} {s['cagr']:5.1f}% Sh {s['sharpe']:.2f} (xs {s['sx']:.2f}) DD {s['dd']:.0f} wo {s['wo']:.1f} | " + " ".join(f"{v:.0f}" for v in s["by"].values()), flush=True); return s
def diff(a, b, n=""):
    """gain of a over b on the same days: points a year, t (days and months), years better, and at equal swings"""
    m = (yr >= 2016) & (days <= np.datetime64("2026-12-22")); d = (a - b)[m]; k = (b - TB)[m].std() / (a - TB)[m].std(); e = k * (a - TB)[m] - (b - TB)[m]; t = lambda x: x.mean() / x.std() * len(x) ** .5; mo = pd.Series(d).groupby(days[m].astype("datetime64[M]")).sum(); y = pd.Series(d).groupby(yr[m]).sum()
    print(f"      {n} difference {d.mean() * 25200:+.1f} a year (t {t(d):.1f}, months {t(mo):.1f}, {int((y > 0).sum())}/{len(y)} years) | equal swings {e.mean() * 25200:+.1f} (t {t(e):.1f})", flush=True)
def events(vers, fresh=3, cost=1., oc=.001):
    """lots of the listed versions: day -> arrays (column, open/close, half cost, hold, weight a lot, version). fresh: skip a pick whose results were out this many sessions before (99: keep all)"""
    ok = AGE < fresh; out = []
    for q in vers:
        b, c, h, n = VER[q]; k = np.flatnonzero(ok & (SC > c) & (MC >= BANDS[b][0]) & (MC < BANDS[b][1])); out.append(np.c_[k, np.full(len(k), h), np.full(len(k), n), np.full(len(k), q)])
    return np.concatenate(out).astype("i8")
def or_events(jumps=(.05, .08), caps=(1.5e8, 3e8), ranks=(.5, .7, .8), slots=(20, 30), holds=(0, 1, 2)):
    """Overlooked Results: every version is a set of lots; ids from 100"""
    out, q = [], 100
    for cp in caps:
        for jp in jumps:
            for rk in ranks:
                k = np.flatnonzero((OR_["cap"] < cp) & (OR_["jump"] > np.log(1 + jp)) & (OR_["sc"] > rk))
                for n in slots:
                    for h in holds: out.append(np.c_[KF + k, OR_["x"][k, h] - OR_["i"][k], np.full(len(k), n), np.full(len(k), q)]); q += 1
    return np.concatenate(out).astype("i8"), q - 100
def run(vers, fresh=3, hedge=(1., 0), eng=0., engcap=1., rd=None, rdfirst=False, extra=None, cost=1., oc=.001, start=S0, borrow=.015, fdscale=1., maxlong=1., fee=.0005, mfin=.01, marg=None, orx=0., sess=None):
    """vers: list, or dict year -> list. hedge: (size, signal row) or dict by year. rd: (day index, weight a unit of equity, net return, evening flag) sorted by day. eng: share of FREE money given to Engine A (its own weights inside), at most engcap of equity.
    marg: dict(small, eng, rd, short) = money the broker asks per dollar held; the sum may never pass equity. Small companies come first (with their hedge), then Engine A, then Report Day, which is closed before the night (no loan is open at night).
    maxlong: gross long allowed over equity (1 = cash account). Above 1 the borrowed money pays bills + mfin."""
    VY = vers if isinstance(vers, dict) else {y: vers for y in range(2014, 2027)}; allv = sorted(set(sum(VY.values(), []))); ev = events(allv, fresh); nor = 1
    if orx: eo_, nor = or_events(); ev = np.concatenate([ev, eo_])
    o = np.lexsort((-SC[ev[:, 0]], I[ev[:, 0]])); ev = ev[o]; di = I[ev[:, 0]]; L0, L1 = np.searchsorted(di, np.arange(T)), np.searchsorted(di, np.arange(T), side="right"); act = {y: set(v) for y, v in VY.items()}
    HY = hedge if isinstance(hedge, dict) else {y: hedge for y in range(2014, 2027)}
    pj, pv, px, ph, pq, pn = (np.zeros(0, k) for k in ("i8", "f8", "i8", "f8", "i8", "i8")); eq = 1.; ret, inv, rdu, engu, hu = (np.zeros(T) for _ in range(5)); hs = 0.; ewp = np.zeros(EW.shape[1]); cnt = {}; prev_e = 0.; trades = []
    if rd is not None: r0, r1 = np.searchsorted(rd[0], np.arange(T)), np.searchsorted(rd[0], np.arange(T), side="right")
    gross = np.zeros(T)
    if sess is not None: s0, s1 = np.searchsorted(sess[0], np.arange(T)), np.searchsorted(sess[0], np.arange(T), side="right")
    ssu = np.zeros(T)
    for t in range(start, T):
        y = yr[t]; e0 = eq; pl = 0.; av = act[y]; nv = len(av)
        def buy(sel, close):
            nonlocal pj, pv, px, ph, pq, pn, pl, lo
            free = (maxlong * e0 if marg is None else min(maxlong * e0, e0 / (marg["small"] + marg["short"] * HY[y][0] * SIG[HY[y][1]][t - 1]))) - lo
            for k, h, n, q in ev[sel]:
                if (q < 100 and q not in av) or np.isfinite(EO[k]) == close: continue
                if ((pq == q) & (px >= 0)).sum() >= n or ((pn == NAME[k]) & (pq == q)).any(): continue
                un = fdscale / (n * nv) if q < 100 else orx / (n * nor); w = min(e0 * un, free)
                if w < .2 * e0 * un: continue
                free -= w; lo += w; hc = HC[k] * cost; v = w * (1 - hc); pl -= w * hc
                if not close: g = 1 / (EO[k] * (1 + oc * cost)); pl += v * (g - 1); v *= g
                pj, pv, px, ph, pq, pn = np.r_[pj, C[k]], np.r_[pv, v], np.r_[px, t + h], np.r_[ph, hc], np.r_[pq, q], np.r_[pn, NAME[k]]
        # overnight + day on what was held
        held = lo = pv.sum(); idle = max(e0 - held - prev_e, -10 * e0)
        if len(pv): g = R[t, pj]; pl += float((pv * g).sum()); pv = pv * (1 + g)
        sel = np.arange(L0[t], L1[t])
        if len(sel): buy(sel, False)
        # Session Reports: bought at yesterday's close with the cash that was free then (never a loan at night), sold at this close
        ss = 0.
        if sess is not None and s1[t] > s0[t]:
            u = slice(s0[t], s1[t]); w = sess[1][u].astype("f8"); fr = 1 - (held + prev_e) / e0
            if marg is not None: fr = min(fr, (1 - (marg["small"] * held + marg["short"] * hs + marg["eng"] * prev_e) / e0) / marg["rd"])
            k_ = min(1., max(fr, 0.) / w.sum()); ss = k_ * w.sum(); pl += e0 * k_ * float((w * sess[2][u]).sum()) - e0 * ss * TB[t]; ssu[t] = ss
        # lo = lots at last close plus what was bought at this opening: known at the opening
        want = float(rd[1][r0[t]:r1[t]].sum()) if rd is not None and r1[t] > r0[t] else 0.
        if eng:
            fr = eng * (maxlong * e0 - lo - ss * e0) / e0 if marg is None else min(eng * (e0 - lo - ss * e0), (e0 - marg["small"] * lo - marg["short"] * hs - marg["rd"] * ss * e0) / marg["eng"]) / e0
            wn = EW[t - 1] * min(engcap, max(0., fr - (want if rdfirst else 0.))); wo = ewp; on = float((wo * EON[t]).sum()); dr = wo * (1 + EON[t]); pl += e0 * (on + float((wn * EID[t]).sum()) - fee * cost * np.abs(wn - dr).sum()); ewp = wn * (1 + EID[t]); engu[t] = wn.sum()
        if want > 0:
            u = slice(r0[t], r1[t]); w = rd[1][u].astype("f8"); room = max(maxlong * e0 - lo - (engu[t] + ss) * e0, 0) / e0 if marg is None else max(e0 - marg["small"] * lo - marg["short"] * hs - marg["eng"] * engu[t] * e0 - marg["rd"] * ss * e0, 0) / e0 / marg["rd"]; k_ = min(1., room / want); pl += e0 * k_ * float((w * rd[2][u]).sum()) - e0 * k_ * float(w[rd[3][u] > 0].sum()) * TB[t]; rdu[t] = k_ * want
        pl += idle * (TB[t] if idle >= 0 else TB[t] + mfin / 252)
        # IWM short held since last evening
        pl -= hs * IWM[t] + hs * borrow / 252; hd = hs * (1 + IWM[t])
        out_ = px == t
        if out_.any(): pl -= float((pv[out_] * ph[out_]).sum()); keep = ~out_; pj, pv, px, ph, pq, pn = (u_[keep] for u_ in (pj, pv, px, ph, pq, pn))
        if len(sel): buy(sel, True)
        h_, s_ = HY[y]; lo = pv.sum(); orv = pv[pq >= 100].sum(); hs = h_ * SIG[s_][t] * (lo - orv) + orv; pl -= abs(hs - hd) * .0005 * cost
        eq = e0 + pl; ret[t] = pl / e0; inv[t] = pv.sum() / eq; hu[t] = hs / eq; gross[t] = inv[t] + engu[t]
        ewp = ewp * e0 / eq if eng else ewp; prev_e = ewp.sum() * eq if eng else 0.
    return (ret, dict(inv=inv, rd=rdu, eng=engu, hedge=hu, gross=gross, sess=ssu))
def pickv(Ms, y0=2014, top=5): sh = lambda x: x.mean() / x.std() if x.std() > 0 else -9; return {Y: list(np.argsort([-sh(m[(yr >= y0) & (yr < Y)] - 0 * TB[(yr >= y0) & (yr < Y)]) for m in Ms])[:top]) for Y in range(2015, 2027)}
