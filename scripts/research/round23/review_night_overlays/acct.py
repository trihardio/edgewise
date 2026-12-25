"""Blind step 2: one US account in dollars. Desk + Engine A + day half + overlay, margin counted each evening and each morning."""
from mine import *
import sys; sys.path.insert(0, str(R23 / "review_portfolio"))
import own23 as Q; O = Q.O
U = pd.read_parquet(PF / "us_use.parquet").reindex(DT).fillna(0.); wd = lambda s: s.reindex(DT).fillna(0.).to_numpy()
def base(x2=False):
    R = Q.panel(x2); d = pd.read_csv(R23 / "review_nq_shares/data" / ("day_mine_x2.csv" if x2 else "day_mine.csv")); d = pd.Series(d.iloc[:, 1].to_numpy(), pd.to_datetime(d.iloc[:, 0].astype(str).str[:10]))
    return R, wd(R.desk_new), wd(R.engineA), wd(d), (DT >= d.index[0])
def account(t, d, sc, ch, desk, eng, day, S=1 / 3, wE=.215, E0=100_000., cost=1., auc=.25, small=.5, cap=.9, extra=.015, qm=.30, fee=.35, hedge=.5, grow=False, versions=None, wD=None, small_ov=None):
    """returns of the whole US money and of the overlay alone (after interest). Overlay positions drift; a buy is S*equity/5/slots; the total stays under S of the equity; evening margin of everything at most `cap`, overlay buys are cut first, then positions are sold.
    ch: year -> versions. small: margin on small companies. fee: dollars an order, one order a stock and day. grow=False: orders and fees judged at E0 for ever (the return is that of an account that pays out)"""
    vs = {y: (versions if versions is not None else list(u)) for y, u in ch.items()}; wD = 1 - wE if wD is None else wD; so = small if small_ov is None else small_ov; picks = {}
    for v in sorted({x for u in vs.values() for x in u}): p = np.flatnonzero(sel(t, sc, GRID[v]) & (d["e1_"] >= A16)); p = p[np.lexsort((-np.nan_to_num(sc[p]), d["e1_"][p]))]; picks[v] = {k: p[d["e1_"][p] == k] for k in np.unique(d["e1_"][p])}
    pos, eq, hd = [], E0, 0.; ret, ov, inv, room, use, loan, cutd = (np.zeros(T) for _ in range(7)); trades = []; norders = 0
    lots, hdg, rep, ses, bou, cash = (U[c].to_numpy() for c in ("lots", "hedge", "report", "session", "bought", "cash")); cum = dict(price=0., cost=0., hedge=0., fin=0., fee=0.)
    for k in range(A16, ZZ):
        # morning: margin of what is held overnight, the rest is the day half's
        held = sum(p[4] for p in pos) / eq; u = .9 * wE + wD * (small * lots[k] + .3 * hdg[k] + .5 * rep[k] + .5 * ses[k]) + so * held + .3 * hd / eq; room[k] = np.clip((1 - u) / qm, 0, 1); use[k] = u
        idle = max(0., wD * (cash[k] - hdg[k] / 2) - max(0., wE + wD - 1)); need = held + hd / eq / 2; ln = max(0., need - idle); loan[k] = ln
        fin = eq * (need * TB[k] + ln * extra / 252); g_h = hd / 2 * TWM[k]; pr = co = fe = 0.; keep = []; out = set()
        for p in pos:                                     # p: event, version, buy day, hold, value, cost of a side, buy value
            i = p[0]; r = d["row_"][i]; o = min(k - d["k_"][i], 79); nv = p[4] * np.exp(PL[r, o] - PL[r, o - 1]) if k - d["k_"][i] <= 79 else p[4]
            if k > d["last_"][i]: nv = p[4] * (.5 if d["unex_"][i] else 1.); pr += nv - p[4]; co += nv * p[5]; out.add(i); trades.append((i, p[1], p[2], k, nv * (1 - p[5]) / p[6] - 1, nv - p[6]))
            elif k >= p[2] + p[3] and (PH[r, o] or k >= p[2] + p[3] + 10): pr += nv - p[4]; co += nv * p[5]; out.add(i); trades.append((i, p[1], p[2], k, nv * (1 - p[5]) / p[6] - 1, nv - p[6]))
            else: pr += nv - p[4]; keep.append((p[0], p[1], p[2], p[3], nv, p[5], p[6]))
        pos = keep; b_ = wE * eng[k] + wD * desk[k] + room[k] * day[k]; e1 = eq * (1 + b_) + pr + g_h - fin
        # evening: margin first
        nx = min(k + 1, ZZ - 1); ub = .9 * wE + wD * (small * lots[nx] + .3 * hdg[nx] + .5 * bou[k]); val = sum(p[4] for p in pos); per = so + .3 * hedge * 2; free = max(0., (cap - ub) * e1 / per)
        if val > free and val > 0:
            f = free / val; cutd[k] = (val - free) / e1; co += (val - free) * np.mean([p[5] for p in pos]); fe += fee * len({p[0] for p in pos}); pos = [(*p[:4], p[4] * f, p[5], p[6] * f) for p in pos]; val *= f
        new = {}; y = yr[k]
        for v in vs[y]:
            q = picks[v].get(k); 
            if q is None: continue
            mine = {d["j_"][p[0]] for p in pos if p[1] == v}; nh = len(mine); sl, ho = GRID[v][3:]; vv = sum(p[4] for p in pos if p[1] == v)
            for i in q:
                if d["j_"][i] in mine or nh >= sl: continue
                x = min(S * e1 / len(vs[y]) / sl, S * e1 / len(vs[y]) - vv, S * e1 - val, free - val)
                if x <= 0: continue
                nh += 1; vv += x; val += x; mine.add(d["j_"][i]); new.setdefault(i, []).append((v, ho, x))
        for i, q in new.items():
            tot = sum(x for _, _, x in q); c = side(d, i, tot * (1 if grow else E0 / e1), cost, auc)
            for v, ho, x in q: co += x * c; pos.append((i, v, k, ho, x, c, x))
        no = len(out) + len(new); val = sum(p[4] for p in pos); h2 = hedge * 2 * val * .5; h2 = val * hedge * 2; dh = abs(h2 - hd)
        if hedge and (dh > .02 * S * e1 or val == 0): co += dh / 2 * .0005 * cost; hd = h2; no += dh > 0
        fe += no * fee * (1 if grow else e1 / E0) * (1 if fee else 0); norders += no; o_ = pr + g_h - fin - co - fe; e2 = eq * (1 + b_) + o_; ret[k] = e2 / eq - 1; ov[k] = o_ / eq; inv[k] = val / e2; eq = e2
        for a, x in zip(cum, (pr, co, g_h, fin, fe)): cum[a] += x / (eq / (1 + ret[k]))
    I = dict(inv=inv, room=room, use=use, loan=loan, cut=cutd, trades=trades, orders=norders, cum={a: round(100 * x / 10.96, 2) for a, x in cum.items()}); return ret, ov, I
def load(which="given", auc="careful"):
    t = pd.read_parquet(W / "t6.parquet"); z = np.load(ME / "data/r1.npz"); sc = t.sc.to_numpy() if which == "given" else z["mysc"]; return t, arr(t), sc, choose(z[f"P_{which}_{auc}"].astype(float))
