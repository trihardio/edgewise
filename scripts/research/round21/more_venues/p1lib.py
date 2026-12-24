"""Small-Coin Carry with more short venues, a cap on the money at one exchange, and what is lost when an exchange fails.
Accounting is the round 20 reviewer's (review_carry/cc.py, capped at 100%, "prev" exit on delisting); only the choice of pair and the exchange caps are new.
Venues: spot = Binance, gs = Gate, bs = Bybit, ks = KuCoin spot; bn, by, hl, gp = Gate, mx = MEXC, kc = KuCoin perps. selfcheck() compares the old venue set with cc.run."""
import itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; CD = H.parents[1] / "round20/carry/data"
import os
os.chdir(H.parents[3])
sys.path.insert(0, str(H.parents[1] / "round20/review_carry"))
import cc
rd = cc.rd; IDX = cc.IDX
NEW = {"gp": "gate", "mx": "mexc", "kc": "kucoin"}
EX = dict(spot="BIN", bn="BIN", gs="GATE", gp="GATE", bs="BYB", by="BYB", hl="HL", mx="MEXC", kc="KUC", ks="KUC")
PAY = {}                                                          # long perp venue -> funding expected to be paid
NAMES = ["BIN", "GATE", "BYB", "HL", "MEXC", "KUC"]
cc.FEE_P |= dict(gp=7.5, mx=4, kc=6); cc.FEE_S |= dict(ks=10); cc.SLIP_S |= dict(ks=50)
SLIP_P = dict(bn=10, by=10, hl=10, gp=16, mx=10, kc=40)   # live books, 24 December 2026, $5,000 a trade, coins over $2m a day (books_live.py)


def load(venues=("gp", "mx", "kc"), ks=False, wide=False, gspot=True):
    """Extends the reviewer's arrays in place with the new venues and with Gate spot for coins the old panel lacked."""
    W = {}
    for v in venues:
        F = {}
        for f in "ohlcq": F[f] = {}
        F["f"] = {}
        for p in (D / f"px_{NEW[v]}").glob("*.parquet"):
            fp = D / f"fund_{NEW[v]}/{p.name}"
            if not fp.exists(): continue
            x = pd.read_parquet(p); x.index = pd.to_datetime(x.t, unit="s", utc=True)
            y = pd.read_parquet(fp); s = y.r.astype(float); s.index = (pd.to_datetime(y.t, unit="s", utc=True) - pd.Timedelta(seconds=60)).dt.floor("D"); s = s.groupby(level=0).sum()
            for f in "ohlcq": F[f][p.stem] = x[f].where(x[f] > 0) if f != "q" else x[f]
            F["f"][p.stem] = s.reindex(x.index)
        W[v] = {f: pd.DataFrame(z).reindex(IDX) for f, z in F.items()}
    gsx = {}
    for p in (D / "px_gspot").glob("*.parquet") if gspot else ():
        x = pd.read_parquet(p); x.index = pd.to_datetime(x.t, unit="s", utc=True); gsx[p.stem] = x
    sp = set().union(*[rd(v, "o").columns for v in ("spot", "gs", "bs")], gsx); pe = set().union(*[rd(v, "o").columns for v in ("bn", "by", "hl")], *[W[v]["o"].columns for v in venues])
    if wide: sp = sp | pe                                                                 # perps without a spot market, for spreads between perps
    old, C = cc.C, sorted(set(cc.C) | (sp & pe)); al = lambda x: x.reindex(index=IDX, columns=C).to_numpy("float64")
    gf = {f: rd("gs", f).join(pd.DataFrame({c: x[f] for c, x in gsx.items() if c not in rd("gs", f)}).reindex(IDX)) for f in "ocq"}
    get = lambda v, f: gf[f] if v == "gs" else rd(v, f)
    med = lambda x: al(x.rolling(30, min_periods=20).median().shift(1))
    j = [C.index(c) for c in old]
    for v in ("bn", "by", "hl"):                                                         # keep the reviewer's patched December bars
        for f in cc.P[v]: y = np.full((len(IDX), len(C)), np.nan); y[:, j] = cc.P[v][f]; cc.P[v][f] = y
    for v in ("spot", "gs", "bs") + (("ks",) if ks else ()): cc.S[v] = {f: al(get(v, f)) for f in "oc"} | {"q": med(get(v, "q"))}
    for v in venues: cc.P[v] = {f: al(W[v][f]) for f in "ohlcf"} | {"q": med(W[v]["q"])}
    cc.C = C; cc.maj = np.array([c in cc.MAJ for c in C]); cc.SV = tuple(cc.S); cc.PV = tuple(cc.P); cc.PAIRS = [(s, p) for s in cc.SV for p in cc.PV]
    return {v: W[v]["o"].shape[1] for v in venues}, len(old), len(C)


def cost_side(s, p, mult=1.0):
    ss = np.where(cc.maj & (s == "spot" or s[:2] == "L_"), 2, cc.SLIP_S[s]); sp = np.where(cc.maj, 2, SLIP_P[p])
    return mult * (cc.FEE_S[s] + ss + cc.FEE_P[p] + sp) / 1e4


cc.cost_side = cost_side


def cands(pre, hold, mgn=1 / 3):
    sig, ok, cst = pre; keys = list(ok); T = lambda s: (cc.TB * hold * ((mgn if s[:2] == "L_" else 1) + mgn))[:, None]; out = []
    for k, (s, p) in enumerate(keys):
        with np.errstate(all="ignore"): e = np.where(ok[s, p], (sig[p] - PAY.get(s, 0)) * hold - 2 * cst[s, p] - T(s), np.nan)
        d, c = np.nonzero(e > 0); out.append(np.c_[d, c, np.full(len(d), k), e[d, c]])
    a = np.concatenate(out); a = a[np.lexsort((a[:, 2], -a[:, 3], a[:, 0]))]; i = np.searchsorted(a[:, 0], np.arange(len(IDX) + 1))
    return [[(int(z[1]), int(z[2]), z[3]) for z in a[i[d]:i[d + 1]]] for d in range(len(IDX))]


def run(pre, cd, slots=10, hold=20, leave=0., swap=True, xcap=None, t0="2020-01-01", t1="2026-12-21", mgn=1 / 3, gapstop=None, trades=None, use=None):
    sig, ok, cst = pre; keys = list(ok); P, S, TB, maj = cc.P, cc.S, cc.TB, cc.maj; i0, i1 = (IDX.get_loc(pd.Timestamp(t, tz="UTC")) for t in (t0, t1)); cap = 1 + mgn
    eq, H_, out = 1., [], []; xcap = xcap or {}
    ms = lambda s: mgn if s[:2] == "L_" else 1.                                          # a long perp ties up margin only
    sg = lambda h: (lambda z: z if z == z else 0)(sig[h["p"]][d, h["c"]] - (PAY[h["s"]][d, h["c"]] if h["s"] in PAY else 0))
    money = lambda h: h["q"] * (h["S"] * ms(h["s"]) + h["P"] * mgn)
    lim = lambda x: xcap.get(x, xcap.get("*", 9.))

    def ex(H):
        z = dict.fromkeys(NAMES, 0.)
        for h in H: z[EX[h["s"]]] += h["q"] * h["S"] * ms(h["s"]); z[EX[h["p"]]] += h["q"] * h["P"] * mgn
        return z
    for d in range(i0, i1 + 1):
        if d > i0:                                                                       # 1. profit from open to open: cc.run line for line
            keep = []; pnl = max(eq - sum(map(money, H_)), 0) * TB[d - 1]; wl, wm, legs = {}, {}, {}
            for h in H_:                                                                 # margin test on yesterday's high (short) and low (long perp)
                hi = P[h["p"]]["h"][d - 1, h["c"]]; hi = h["P"] if not hi > 0 else max(hi, h["P"]); L = [(h["p"], h["q"] * (hi - h["P"]), h["q"] * h["P"] * mgn)]
                if "l" in S[h["s"]]: lo = S[h["s"]]["l"][d - 1, h["c"]]; lo = h["S"] if not lo > 0 else min(lo, h["S"]); L.append((h["s"], h["q"] * (h["S"] - lo), h["q"] * h["S"] * mgn))
                for v, a, m in L: wl[v] = wl.get(v, 0) + a; wm[v] = wm.get(v, 0) + m; legs.setdefault(v, []).append((a, m, id(h)))
            forced = set()
            for v in wl:
                L, M = wl[v], wm[v]
                for a, m, i in sorted(legs[v], key=lambda z: -z[0]):
                    if L <= .9 * M: break
                    forced.add(i); L -= a; M -= m
            for h in H_:
                s, p, c = h["s"], h["p"], h["c"]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; dead = not (So > 0 and Po > 0)
                if dead: So, Po = h["S"], h["P"]
                f = P[p]["f"][d - 1, c]; f = 0. if np.isnan(f) or dead else f
                if "f" in S[s] and not dead: f -= np.nan_to_num(S[s]["f"][d - 1, c]) * h["S"] / h["P"]
                g = h["q"] * ((So - h["S"]) - (Po - h["P"]) + f * h["P"])
                if id(h) in forced: g = min(g, 0) - .04 * h["q"] * h["P"]
                h["S"], h["P"] = So, Po; pnl += g; h["pnl"] += g; h["fund"] += f * h["q"] * h["P"]
                if dead or id(h) in forced:
                    x = cst[s, p][c] * h["q"] * So; pnl -= x; h["pnl"] -= x; h["why"] = "dead" if dead else "forced"; h["out"] = d
                    if trades is not None: trades.append(h)
                else: keep.append(h)
            H_ = keep; out.append(pnl / eq); eq += pnl
        fee = 0.

        def shut(h, why):
            nonlocal fee
            x = cst[h["s"], h["p"]][h["c"]] * h["q"] * h["S"]; fee += x; h["pnl"] -= x; h["why"] = why; h["out"] = d
            if trades is not None: trades.append(h)

        def cut(h, k):
            nonlocal fee
            x = cst[h["s"], h["p"]][h["c"]] * h["q"] * (1 - k) * h["S"]; fee += x; h["pnl"] -= x; h["q"] *= k
        for h in list(H_):
            z = sig[h["p"]][d, h["c"]] - (PAY[h["s"]][d, h["c"]] if h["s"] in PAY else 0)
            if z < leave * TB[d] * cap or (gapstop and P[h["p"]]["c"][d - 1, h["c"]] / S[h["s"]]["c"][d - 1, h["c"]] - 1 > gapstop): shut(h, "leave"); H_.remove(h)
        slot = eq / slots
        for h in H_:
            u = money(h)
            if u > 1.35 * h["u0"] and u > slot: cut(h, max(slot, h["u0"]) / u); h["u0"] = max(slot, h["u0"])
        used = sum(map(money, H_))
        if used > eq - fee:
            k = (eq - fee) / used
            for h in H_: cut(h, k); h["u0"] = min(h["u0"], money(h))
            used *= k
        if xcap:                                                                         # an exchange that has grown 5 points over its cap goes back to the cap
            for x, v in ex(H_).items():
                if v > (lim(x) + .05) * eq:
                    k = lim(x) * eq / v
                    for h in H_:
                        if x in (EX[h["s"]], EX[h["p"]]): cut(h, k); h["u0"] = min(h["u0"], money(h))
            used = sum(map(money, H_))

        def room(k, c, H, sz):
            """Largest size for pair k that keeps both exchanges under their caps."""
            if not xcap: return sz
            s, p = keys[k]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; a = So * ms(s) / (So * ms(s) + Po * mgn); z = ex(H); A, B = EX[s], EX[p]
            if A == B: return min(sz, lim(A) * eq - z[A])
            return min(sz, (lim(A) * eq - z[A]) / a, (lim(B) * eq - z[B]) / (1 - a))

        def buy(c, k, size):
            nonlocal fee
            s, p = keys[k]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; q = size / (So * ms(s) + Po * mgn); x = cst[s, p][c] * q * So; fee += x
            H_.append(dict(c=c, s=s, p=p, q=q, S=So, P=Po, u0=size, n0=q * So, pnl=-x, fund=0., d0=d))
        cnt = {}
        for h in H_: cnt[h["c"]] = cnt.get(h["c"], 0) + 1
        top = lambda c: 3 if maj[c] else 1; cnt0 = dict(cnt)
        full = False
        for c, k, e in cd[d]:
            while cnt.get(c, 0) < top(c):
                if eq - fee - used < .5 * slot: full = True; break
                sz = room(k, c, H_, min(slot, eq - fee - used))
                if sz < .5 * slot: break
                buy(c, k, sz); used += sz; cnt[c] = cnt.get(c, 0) + 1
            if full: break
        if swap and used > .85 * eq:
            todo, seen = [], set()
            for c, k, e in cd[d]:                                                        # a coin swapped out today is not bought back today; without caps only a coin's best pair counts
                if xcap or c not in seen: todo += [(c, k)] * (top(c) - cnt0.get(c, 0)); seen.add(c)
            for c, k in todo:
                if cnt.get(c, 0) >= top(c) or not H_: continue
                w = min(H_, key=sg)
                if (sg(dict(s=keys[k][0], p=keys[k][1], c=c)) - sg(w)) * hold - 2 * cst[keys[k]][c] < .02:
                    if xcap: continue
                    break
                sz = room(k, c, [h for h in H_ if h is not w], min(money(w), slot))
                if sz < .5 * min(money(w), slot): continue
                shut(w, "swap"); H_.remove(w); cnt[w["c"]] -= 1; buy(c, k, sz); cnt[c] = cnt.get(c, 0) + 1
        if use is not None:
            z = ex(H_); n = dict.fromkeys([f"n_{x}" for x in NAMES], 0.)                  # n_X: value of the legs left bare elsewhere when X fails
            for h in H_:
                if EX[h["s"]] != EX[h["p"]]: n["n_" + EX[h["s"]]] += h["q"] * h["P"]; n["n_" + EX[h["p"]]] += h["q"] * h["S"]
            use.append({x: v / eq for x, v in (z | n).items()})
        if out: out[-1] = (1 + out[-1]) * (1 - fee / eq) - 1
        eq -= fee
    if trades is not None:
        for h in H_: h["why"] = "end"; h["out"] = i1; trades.append(h)
    out[-1] = (1 + out[-1]) * (1 - sum(cst[h["s"], h["p"]][h["c"]] * h["q"] * h["S"] for h in H_) / eq) - 1
    return pd.Series(out, IDX[i0:i1])


GRID = list(itertools.product((10, 20), (10, 20, 40), (0., .5), (False, True)))


def grid(sv, pv, xcap=None, Ns=(7, 14, 30), gapstop=None, **k):
    out = {}
    for N in Ns:
        pre = cc.prep(N, sv=sv, pv=pv, **k); cd = {h: cands(pre, h) for h in (10, 20, 40)}
        for g in GRID: out[(N, *g)] = run(pre, cd[g[1]], *g, xcap=xcap, gapstop=gapstop)
    return pd.DataFrame(out)


def chain(G):
    t = pd.Series(cc.TB, IDX).reindex(G.index); r, pick = [], {}
    for y in range(2021, 2028):
        k = G[G.index.year < y].sub(t[G.index.year < y], axis=0).mean().idxmax(); pick[y] = k
        r.append(G.loc[G.index.year == y, k])
    return pd.concat(r), pick


def line(n, r):
    s, y = cc.stats(r); a, b = cc.stats(r["2022":], 0)[0], cc.stats(r["2025":], 0)[0]
    return f"{n:26s} {float(s['cagr']):6.2f} sr {float(s['sr']):5.2f} dd {float(s['dd']):5.2f} xs {float(s['xs']):6.2f} | {[float(v) for v in y.values()]} | from22 {float(a['cagr']):5.1f} xs {float(a['xs']):5.1f} | 25-26 {float(b['cagr']):5.1f} xs {float(b['xs']):5.1f} | Dec {((1 + r['2026-12':]).prod() - 1) * 100:5.2f}"


def long_perps(venues):
    """Every perp venue can also hold the long leg: name L_<venue>, margin a third, pays the funding, liquid at $5m a day like the short leg."""
    al = lambda x: x.reindex(index=IDX, columns=cc.C).to_numpy("float64")
    for v in venues:
        k = "L_" + v; q = cc.P[v]["q"]; l = cc.P[v]["l"] if "l" in cc.P[v] else al(rd(v, "l"))
        cc.S[k] = dict(o=cc.P[v]["o"], c=cc.P[v]["c"], f=cc.P[v]["f"], l=l, q=np.where(q > 5e6, q, 0.)); EX[k] = EX[v]; cc.FEE_S[k] = cc.FEE_P[v]; cc.SLIP_S[k] = SLIP_P[v]
    cc.PAIRS = [(s, p) for s in cc.S for p in cc.P if s[2:] != p]


def pay(venues, N, lag=0):
    """Funding a long is expected to pay: the larger of the 3-day and N-day mean."""
    PAY.clear()
    for v in venues:
        f = pd.DataFrame(cc.P[v]["f"]); PAY["L_" + v] = np.fmax(f.rolling(3, min_periods=3).mean(), f.rolling(N, min_periods=N).mean()).where(f.notna()).shift(1 + lag).to_numpy()
