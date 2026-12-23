"""Reviewer's own rebuild of small_coin_carry, written from the claim text only. Decide and fill at the open of day d (00:00 UTC) with
funding stamps up to and including that 00:00; pnl runs open to open."""
import numpy as np, pandas as pd
D = "scripts/research/round20/carry/data/"
SV, PV = ("spot", "gs", "bs"), ("bn", "by", "hl")
FEE_S = dict(spot=10, gs=20, bs=10); FEE_P = dict(bn=5, by=5.5, hl=4.5)
SLIP_S = dict(spot=10, gs=35, bs=20)
MAJ = ("BTC", "ETH", "BNB", "SOL", "XRP")
rd = lambda v, f: pd.read_parquet(D + f"p_{v}_{f}.parquet")
IDX = rd("bn", "o").index
C = sorted({c for v in SV for c in rd(v, "o").columns} & {c for v in PV for c in rd(v, "o").columns})
al = lambda x: x.reindex(index=IDX, columns=C).to_numpy(float)
S = {v: {f: al(rd(v, f)) for f in "oc"} for v in SV}
P = {v: {f: al(rd(v, f)) for f in "ohcf"} for v in PV}
import os
if os.path.exists("scripts/research/round20/review_carry/data/dec_patch.pkl"):      # December bars of perps the lab stopped fetching on 30 November
    PATCH = pd.read_pickle("scripts/research/round20/review_carry/data/dec_patch.pkl")
    for (v, f), x in ((k, x) for k, x in PATCH.items() if k[1] != "q"):
        for c in x:
            if c in C:
                j = C.index(c); y = P[v][f][:, j]; z = x[c].reindex(IDX).to_numpy(float); m = np.isnan(y) & ~np.isnan(z); y[m] = z[m]
med = lambda v: al((rd(v, "q").astype(float).combine_first(PATCH[v, "q"]) if v in ("bn", "by") else rd(v, "q")).rolling(30, min_periods=20).median().shift(1))
for v in SV: S[v]["q"] = med(v)
for v in PV: P[v]["q"] = med(v)
tb = pd.read_parquet(D + "tbill.parquet").tbill
tb.index = pd.DatetimeIndex(tb.index).tz_localize("UTC") if pd.DatetimeIndex(tb.index).tz is None else tb.index
TB = tb.shift(1).reindex(IDX, method="ffill").to_numpy() / 100 / 365      # yesterday's rate
maj = np.array([c in MAJ for c in C])
CAP = 4 / 3
PAIRS = [(s, p) for s in SV for p in PV]


def cost_side(s, p, mult=1.0):
    """fees and slippage for one trip (open or close, both legs), by coin, as a share of coin value"""
    ss = np.where(maj & (s == "spot"), 2, SLIP_S[s]); sp = np.where(maj, 2, 10)
    return mult * (FEE_S[s] + ss + FEE_P[p] + sp) / 1e4


def prep(N, mult=1.0, lag=0, sv=SV, pv=PV, gap=.03, qp=5e6, qs=5e5):
    sig = {}
    for p in pv:
        f = pd.DataFrame(P[p]["f"])
        x = np.fmin(f.rolling(3, min_periods=3).mean(), f.rolling(N, min_periods=N).mean()).where(f.notna())
        sig[p] = x.shift(1 + lag).to_numpy()                                       # f[d-1] = stamps in (d-1 00:00, d 00:00]
    ok = {}
    for s, p in PAIRS:
        if s not in sv or p not in pv: continue
        sc, pc = np.roll(S[s]["c"], 1 + lag, 0), np.roll(P[p]["c"], 1 + lag, 0)
        with np.errstate(all="ignore"):
            ok[s, p] = (np.roll(P[p]["q"], lag, 0) > qp) & (np.roll(S[s]["q"], lag, 0) > qs) & (np.abs(pc / sc - 1) < gap) & (S[s]["o"] > 0) & (P[p]["o"] > 0)
    return sig, ok, {k: cost_side(*k, mult) for k in ok}


def run(pre, slots=10, hold=20, leave=0., swap=True, t0="2020-01-01", t1="2026-12-21", gapstop=None, eq0=1.0, trades=None, mgn=1 / 3, feas=False, dead="close", halt=0., use=None):
    """feas: never more money tied up than the account has (trim everything in proportion). dead: how a pair ends when a leg stops trading:
    "close" = both legs at their last closes, a day after nobody could act; "prev" = both at the open of the last day, as after a public delisting notice.
    use: list that gets the share of money tied up each day."""
    sig, ok, cst = pre
    i0, i1 = IDX.get_loc(pd.Timestamp(t0, tz="UTC")), IDX.get_loc(pd.Timestamp(t1, tz="UTC"))
    keys = list(ok); cap = 1 + mgn
    E = np.full((len(keys), len(IDX), len(C)), np.nan, np.float32)
    for k, (s, p) in enumerate(keys):
        E[k] = np.where(ok[s, p], sig[p] * hold - 2 * cst[s, p] - (TB * hold * cap)[:, None], np.nan)
    bk = np.where(np.isnan(E).all(0), -1, np.nanargmax(np.where(np.isnan(E), -9, E), 0)); be = np.nanmax(np.where(np.isnan(E), -9, E), 0)
    eq, H, out = eq0, [], []
    lastS, lastP = {}, {}
    for d in range(i0, i1 + 1):
        # 1. pnl from open d-1 to open d
        pnl = 0.; keep = []
        if d > i0:
            used = sum(h["q"] * (h["S"] + h["P"] * mgn) for h in H)
            pnl += max(eq - used, 0) * TB[d - 1]
            wl, wm = {}, {}
            for h in H:                                                             # margin test on yesterday's high
                hi = P[h["p"]]["h"][d - 1, h["c"]]; hi = h["P"] if not hi > 0 else max(hi, h["P"])
                h["hiloss"] = h["q"] * (hi - h["P"]); wl[h["p"]] = wl.get(h["p"], 0) + h["hiloss"]; wm[h["p"]] = wm.get(h["p"], 0) + h["q"] * h["P"] * mgn
            forced = set()
            for p in wl:
                L, M = wl[p], wm[p]
                for h in sorted((h for h in H if h["p"] == p), key=lambda h: -h["hiloss"]):
                    if L <= .9 * M: break
                    forced.add(id(h)); L -= h["hiloss"]; M -= h["q"] * h["P"] * mgn
            for h in H:
                s, p, c = h["s"], h["p"], h["c"]
                So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; dead_ = not (So > 0 and Po > 0)
                if dead_: So, Po = S[s]["c"][d - 1, c], P[p]["c"][d - 1, c]
                if not So > 0: So = h["S"]
                if not Po > 0: Po = h["P"]
                if dead_ and dead == "prev": So, Po = h["S"], h["P"]
                f = P[p]["f"][d - 1, c]; f = 0. if np.isnan(f) or (dead_ and dead == "prev") else f
                g = h["q"] * ((So - h["S"]) - (Po - h["P"]) + f * h["P"])
                if id(h) in forced: g = min(g, 0) - .04 * h["q"] * h["P"]
                h["S"], h["P"] = So, Po
                pnl += g; h["pnl"] += g; h["age"] += 1; h["fund"] += f * h["q"] * h["P"]; h["gap"] = g if False else 0
                if dead_ or id(h) in forced:
                    x = cst[s, p][c] * h["q"] * So; x += halt * h["q"] * So if dead_ else 0; pnl -= x; h["pnl"] -= x; h["why"] = "dead" if dead_ else "forced"; h["out"] = d
                    if trades is not None: trades.append(h)
                else: keep.append(h)
            H = keep
            out.append(pnl / eq); eq += pnl
        fee = 0.
        def shut(h, why):
            nonlocal fee
            x = cst[h["s"], h["p"]][h["c"]] * h["q"] * h["S"]; fee += x; h["pnl"] -= x; h["why"] = why; h["out"] = d
            if trades is not None: trades.append(h)
        # 2. leave
        for h in list(H):
            z = sig[h["p"]][d, h["c"]]
            if (z < leave * TB[d] * cap) or (gapstop and P[h["p"]]["c"][d - 1, h["c"]] / S[h["s"]]["c"][d - 1, h["c"]] - 1 > gapstop):
                shut(h, "leave"); H.remove(h)
        slot = eq / slots
        # 3. trim
        for h in H:
            u = h["q"] * (h["S"] + h["P"] * mgn)
            if u > 1.35 * h["u0"] and u > slot:
                q = h["q"] * max(slot, h["u0"]) / u; x = cst[h["s"], h["p"]][h["c"]] * (h["q"] - q) * h["S"]; fee += x; h["pnl"] -= x
                h["q"] = q; h["u0"] = max(slot, h["u0"])
        used = sum(h["q"] * (h["S"] + h["P"] * mgn) for h in H)
        if feas and used > eq - fee:
            k = (eq - fee) / used
            for h in H:
                x = cst[h["s"], h["p"]][h["c"]] * h["q"] * (1 - k) * h["S"]; fee += x; h["pnl"] -= x; h["q"] *= k; h["u0"] = min(h["u0"], h["q"] * (h["S"] + h["P"] * mgn) )
            used *= k
        # 4. open, 5. swap
        def buy(c, k, size):
            nonlocal fee
            s, p = keys[k]; So, Po = S[s]["o"][d, c], P[p]["o"][d, c]; q = size / (So + Po * mgn)
            x = cst[s, p][c] * q * So; fee += x
            H.append(dict(c=c, s=s, p=p, q=q, S=So, P=Po, u0=size, n0=q * So, pnl=-x, age=0, fund=0., d0=d))
        cnt = {}
        for h in H: cnt[h["c"]] = cnt.get(h["c"], 0) + 1
        cand = [c for c in np.argsort(-be[d]) if be[d, c] > 0]
        L = []
        for c in cand: L += [c] * ((3 if maj[c] else 1) - cnt.get(c, 0))
        for c in L:
            if eq - fee - used < .5 * slot: break
            sz = min(slot, eq - fee - used); buy(c, bk[d, c], sz); used += sz; cnt[c] = cnt.get(c, 0) + 1
        if swap and used > .85 * eq:
            for c in L:
                if cnt.get(c, 0) >= (3 if maj[c] else 1) or not H: continue
                w = min(H, key=lambda h: sig[h["p"]][d, h["c"]] if sig[h["p"]][d, h["c"]] == sig[h["p"]][d, h["c"]] else 0)
                zw = sig[w["p"]][d, w["c"]]; zw = 0 if np.isnan(zw) else zw; k = bk[d, c]
                if (sig[keys[k][1]][d, c] - zw) * hold - 2 * cst[keys[k]][c] < .02: break
                sz = w["q"] * (w["S"] + w["P"] * mgn); shut(w, "swap"); H.remove(w); cnt[w["c"]] -= 1; buy(c, k, min(sz, slot)); cnt[c] = cnt.get(c, 0) + 1
        if use is not None: use.append(sum(h["q"] * (h["S"] + h["P"] * mgn) for h in H) / eq)
        out_fee = fee / eq
        if out: out[-1] = (1 + out[-1]) * (1 - out_fee) - 1
        eq -= fee
    # closing the book at the end is charged
    x = sum(cst[h["s"], h["p"]][h["c"]] * h["q"] * h["S"] for h in H); 
    if trades is not None:
        for h in H: h["why"] = "end"; h["out"] = i1; trades.append(h)
    out[-1] = (1 + out[-1]) * (1 - x / eq) - 1
    return pd.Series(out, IDX[i0:i1])                                               # labelled by the day the return was earned in


def stats(r, y=True):
    e = (1 + r).cumprod(); t = pd.Series(TB, IDX).reindex(r.index); yr = len(r) / 365
    s = dict(cagr=round((e.iloc[-1] ** (1 / yr) - 1) * 100, 2), sr=round((r - t).mean() / (r - t).std() * 365 ** .5, 2), dd=round((1 - e / e.cummax().clip(lower=1)).max() * 100, 2), xs=round(((e.iloc[-1] / (1 + t).prod()) ** (1 / yr) - 1) * 100, 2))
    return s, {int(k): round(((1 + v).prod() - 1) * 100, 1) for k, v in r.groupby(r.index.year)} if y else None
