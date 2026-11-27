# ruff: noqa  (exploratory research script, kept as the record of what was tested)
"""Event study 2026-11-26: four long-only IDX swing ideas that need more than one stock's bars.

Run:  .venv/bin/python scripts/research/idx_new_ideas.py [out.md]
Parameters are fixed below and were fixed before any result was seen; one declared variant per idea; nothing was tuned.
Reading: vault/30-Research/2026-11-26 Four new IDX ideas, event study.md

Data units: fbuy / fsell in the panel are SHARES (raw), not rupiah. Foreign net value = (fbuy - fsell) * raw_close, the
same proxy the Brief uses (brief/signals.py). Traded value is the exchange's rupiah value.
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgewise.research import stock
from edgewise.quant import sectors

COST = 0.006                 # 0.40% fees + 2 x 10 bps slippage per round trip
HOLD = 60                    # close of the 60th session (entry session = session 1, index 0)
ATR_N, ATR_K = 14, 3.0
MIN_HOLD_TREND = 5           # trend exit is checked from the close of session index 5 on, exit next open
IS_SHARE, NBOOT, SEED = 0.70, 2000, 7
MIN_SECTOR = 8


def first(mask):
    k = np.flatnonzero(mask)
    return int(k[0]) if len(k) else len(mask)


def sim(o, h, l, c, ma, e, atr):
    """One trade, entry at open of session e. Returns (net, R, exit_abs_index, exit_type 'o'|'c', sessions_held) or None.
    Stop = entry - 3 ATR, touch (gap through = open). Trend exit = close below 50-day average at session index >= 5 and
    <= 58, exit at next open. Time exit = close of index 59. Earliest real event wins; a stop on the day of a trend
    signal wins (it happens before that close)."""
    entry = o[e]
    L = entry - ATR_K * atr
    if not (np.isfinite(entry) and np.isfinite(L) and L > 0 and entry > 0): return None
    n = HOLD
    lw, cw, mw = l[e:e + n], c[e:e + n], ma[e:e + n]
    if len(lw) < n: return None
    kS = first(lw <= L)
    jT = MIN_HOLD_TREND + first(cw[MIN_HOLD_TREND:n - 1] < mw[MIN_HOLD_TREND:n - 1])   # j in 5..58
    jT = jT if jT < n - 1 else n
    if jT < n and kS > jT:
        k, typ = jT + 1, "o"; px = o[e + k]
        if not np.isfinite(px): px = cw[jT]
        held = k
    elif kS < n:
        k, typ = kS, "s"; px = min(L, o[e + kS]) if np.isfinite(o[e + kS]) else L
        held = k + 1
    else:
        fin = np.flatnonzero(np.isfinite(cw))
        if not len(fin): return None
        k, typ = int(fin[-1]), "c"; px = cw[k]; held = k + 1
    net = px / entry - 1 - COST
    risk = ATR_K * atr / entry
    return net, net / risk, e + k, ("o" if typ == "o" else "c"), held


def selftest():
    T = 80; base = np.full(T, 100.0)
    o = base.copy(); h = base + 1; l = base - 1; c = base.copy(); ma = np.full(T, 90.0)
    # time exit: flat, never touches stop (ATR 2 -> L=94), never below MA
    r = sim(o, h, l, c, ma, 1, 2.0); assert r[2] == 1 + 59 and r[3] == "c" and abs(r[0] - (-COST)) < 1e-12 and r[4] == 60, r
    # stop touch at session index 3 with a gap open at 90: fill at the open (below L=94)
    o2 = o.copy(); l2 = l.copy(); o2[4] = 90; l2[4] = 89
    r = sim(o2, h, l2, c, ma, 1, 2.0); assert r[2] == 4 and abs(r[0] - (90 / 100 - 1 - COST)) < 1e-12 and r[4] == 4, r
    # stop touch intraday without a gap: fill at L
    l3 = l.copy(); l3[6] = 93
    r = sim(o, h, l3, c, ma, 1, 2.0); assert r[2] == 6 and abs(r[0] - (94 / 100 - 1 - COST)) < 1e-12, r
    # trend exit: close below MA at index 4 is ignored (before index 5); at index 5 -> exit at open of index 6
    c4 = c.copy(); c4[1 + 4] = 80
    r = sim(o, h, l, c4, ma, 1, 2.0); assert r[3] == "c" and r[2] == 60, r
    c5 = c.copy(); c5[1 + 5] = 80; o5 = o.copy(); o5[1 + 6] = 97
    r = sim(o5, h, l, c5, ma, 1, 2.0); assert r[2] == 7 and r[3] == "o" and abs(r[0] - (-0.03 - COST)) < 1e-12 and r[4] == 6, r
    # stop on the same session as the trend signal wins
    l6 = l.copy(); l6[1 + 5] = 90
    r = sim(o5, h, l6, c5, ma, 1, 2.0); assert r[2] == 6 and r[3] == "c", r
    # no exit at open after index 58's close (time exit comes first)
    c58 = c.copy(); c58[1 + 59] = 80
    r = sim(o, h, l, c58, ma, 1, 2.0); assert r[2] == 60 and r[3] == "c", r


def fresh(cond):
    cond = cond.fillna(False).astype(bool)
    return cond & ~cond.shift(1, fill_value=False)


def build(p, liq, sector_of):
    """All signal frames from bars closed at t only. Pure function of the panel so it can be causality-tested."""
    C, V = p["close"], p["value"]
    ma20, ma50 = C.rolling(20, min_periods=20).mean(), C.rolling(50, min_periods=50).mean()
    ma200, ma100 = C.rolling(200, min_periods=200).mean(), C.rolling(100, min_periods=100).mean()
    malong = ma200.fillna(ma100)
    ok = ma50.notna() & C.notna()
    above = (C > ma50) & ok
    br = above.sum(axis=1) / ok.sum(axis=1).where(ok.sum(axis=1) > 0)
    # sector breadth, only where the sector has >= 8 stocks with a price and a 50-day average
    sb = pd.DataFrame(np.nan, index=C.index, columns=C.columns)
    sec = pd.Series({t: sector_of.get(t) for t in C.columns})
    for s in sec.dropna().unique():
        cols = list(sec.index[sec == s])
        n = ok[cols].sum(axis=1)
        v = (above[cols].sum(axis=1) / n.where(n >= MIN_SECTOR))
        sb[cols] = np.repeat(v.to_numpy()[:, None], len(cols), axis=1)
    ret60 = C / C.shift(60) - 1
    q80 = ret60.where(liq).quantile(0.8, axis=1)
    top = ret60.ge(q80, axis=0) & ret60.notna()
    brm = br.to_numpy()[:, None]
    B = lambda s: pd.DataFrame(np.repeat(s.fillna(False).to_numpy(bool)[:, None], C.shape[1], axis=1), index=C.index, columns=C.columns)
    out = {"br": br, "sb": sb}
    # 1 FOREIGN ACCUMULATION (net foreign value proxy in rupiah)
    fnet = (p["fbuy"] - p["fsell"]) * p["raw_close"]
    f20 = fnet.rolling(20, min_periods=20).sum(); v20s = V.rolling(20, min_periods=20).sum()
    days_pos = (fnet > 0).astype(float).where(fnet.notna()).rolling(20, min_periods=20).sum()
    c1 = (f20 >= 0.05 * v20s) & (v20s > 0) & (days_pos >= 12) & (C > ma50)
    out["1"] = fresh(c1) & liq
    out["1v"] = fresh(c1 & B(br > 0.40)) & liq
    # 2 WASHOUT RECOVERY
    min10 = br.rolling(10, min_periods=10).min()
    mkt2 = (min10 < 0.20) & ((br - min10) >= 0.08) & (br < 0.50)
    out["mkt2"] = mkt2
    out["2"] = fresh(B(mkt2) & (C > ma20) & top) & liq
    out["2v"] = fresh(B(mkt2) & (C > malong)) & liq
    # 3 STRONG SECTOR IN A WEAK MARKET (variant: market breadth above 50%)
    hi60 = C >= C.rolling(60, min_periods=60).max()
    out["3"] = (B(br < 0.50) & (sb > 0.50) & hi60) & liq
    out["3v"] = (B(br > 0.50) & (sb > 0.50) & hi60) & liq
    # 4 LEADERS THAT HELD
    vol_up = V.rolling(20, min_periods=20).mean() > V.rolling(60, min_periods=60).mean()
    hi20 = C >= C.rolling(20, min_periods=20).max()
    c4 = B(br < 0.35) & (C > ma50) & (C > malong) & vol_up & hi20
    out["4"] = fresh(c4) & liq
    out["4v"] = fresh(c4 & top) & liq
    out["ma50"], out["fnet"] = ma50, fnet
    return out


def causality_check(p, liq, sector_of):
    """Signals computed on the first 900 sessions must equal the same rows computed on all 1202."""
    k = 900
    cut = {key: v.iloc[:k] for key, v in p.items() if isinstance(v, pd.DataFrame) and len(v) == len(p["close"])}
    a = build(cut, liq.iloc[:k], sector_of); b = build(p, liq, sector_of)
    for key in ("1", "1v", "2", "2v", "3", "3v", "4", "4v"):
        assert a[key].equals(b[key].iloc[:k]), f"look-ahead in signal {key}"
    for key in ("br",):
        assert np.allclose(a[key].to_numpy(), b[key].iloc[:k].to_numpy(), equal_nan=True)
    assert a["sb"].equals(b["sb"].iloc[:k])


def boot_ci(vals, months, rng=None):
    """95% interval of the mean, resampling entry months (clusters) with replacement. Seeded per call, so the same
    numbers print wherever the same interval appears."""
    rng = np.random.default_rng(SEED)
    ok = np.isfinite(vals); vals, months = vals[ok], months[ok]
    if len(vals) < 2: return (np.nan, np.nan, np.nan)
    u, inv = np.unique(months, return_inverse=True)
    S = np.bincount(inv, weights=vals); N = np.bincount(inv).astype(float)
    ms = np.empty(NBOOT)
    for b in range(NBOOT):
        ix = rng.integers(0, len(u), len(u)); ms[b] = S[ix].sum() / N[ix].sum()
    lo, hi = np.percentile(ms, [2.5, 97.5])
    return lo, hi, float((ms <= 0).mean())


def main(out):
    selftest()
    ctx = stock.context(); p = ctx.p
    sector_of = sectors.sector_map()
    O, H, Lo, C = (p[k] for k in ("open", "high", "low", "close"))
    liq = ctx.f["liquid"].reindex_like(C).fillna(False).astype(bool)
    known = p["open_known"].reindex_like(C).fillna(False).astype(bool)
    causality_check(p, liq, sector_of)
    sg = build(p, liq, sector_of)
    br = sg["br"]
    T = len(C); cut = int(IS_SHARE * T); idx = C.index
    tr = np.maximum(np.maximum((H - Lo).to_numpy(), (H - C.shift()).abs().to_numpy()), (Lo - C.shift()).abs().to_numpy())
    atr = pd.DataFrame(tr, index=C.index, columns=C.columns).rolling(ATR_N, min_periods=ATR_N).mean().to_numpy(float)
    oT, hT, lT, cT = (np.ascontiguousarray(x.to_numpy(float).T) for x in (O, H, Lo, C))
    o_, c_ = O.to_numpy(float), C.to_numpy(float)
    maT = np.ascontiguousarray(sg["ma50"].to_numpy(float).T)
    kn, liq_ = known.to_numpy(), liq.to_numpy(); tick = C.columns.to_numpy()
    above50 = (C > sg["ma50"]).to_numpy()
    lines = []; P = lines.append
    # ---- coverage
    fb, fs = p["fbuy"], p["fsell"]
    P("### COVERAGE (liquid cells with a foreign figure; share of foreign flow in volume)")
    P("| year | liquid stock-days | foreign figure present | median foreign share of volume |"); P("|---|---|---|---|")
    fsh = ((fb + fs) / (2 * p["raw_volume"].where(p["raw_volume"] > 0)))
    for y in sorted(set(idx.year)):
        m = idx.year == y; L = liq[m]
        P(f"| {y} | {int(L.sum().sum())} | {fb[m].where(L).notna().sum().sum() / L.sum().sum():.1%} | {fsh[m].where(L).stack().median():.1%} |")
    P(f"\nunits check: median (fbuy*raw_close)/value on liquid cells = {((fb * p['raw_close']) / p['value']).where(liq).stack().median():.2f}")
    # ---- trades
    memo = {}

    def one(e, j):
        key = (e, j)
        if key not in memo:
            t = e - 1; a = atr[t, j]
            if e + HOLD > T or not np.isfinite(a) or not kn[e, j]: memo[key] = None
            else: memo[key] = sim(oT[j], hT[j], lT[j], cT[j], maT[j], e, a)
        return memo[key]

    bm = {}

    def bench(t, e, x, typ):
        key = (e, x, typ)
        if key not in bm:
            px = (o_ if typ == "o" else c_)[x]
            r = px / o_[e] - 1 - COST; m = liq_[t] & kn[e] & np.isfinite(r)
            bm[key] = r[m].mean() if m.sum() >= 20 else np.nan
        return bm[key]

    cm = {}

    def control(e):
        """Every liquid stock above its 50-day average at the close of e-1, same exits. Returns array of (net,R,held)."""
        if e not in cm:
            t = e - 1; js = np.flatnonzero(liq_[t] & above50[t]); rows = []
            for j in js:
                r = one(e, j)
                if r is not None: rows.append((r[0], r[1], r[4]))
            cm[e] = np.array(rows) if len(rows) >= 10 else None
        return cm[e]

    def run(S):
        S = S.to_numpy(); rows = []; skipped = dict(open_unknown=0, window=0, bad=0, locked=0)
        for j in range(S.shape[1]):
            lock = -1
            for t in np.flatnonzero(S[:, j]):
                e = t + 1
                if e <= lock: skipped["locked"] += 1; continue
                if e + HOLD > T: skipped["window"] += 1; continue
                if not kn[e, j]: skipped["open_unknown"] += 1; continue
                r = one(e, j)
                if r is None: skipped["bad"] += 1; continue
                net, R, x, typ, held = r; lock = x
                ct = control(e)
                rows.append(dict(stock=tick[j], t=t, e=e, br=br.iloc[t], x=x, net=net, R=R, held=held, oos=e >= cut, year=idx[e].year,
                                 month=idx[e].strftime("%Y-%m"), bench=bench(t, e, x, typ),
                                 cmean=ct[:, 0].mean() if ct is not None else np.nan))
        d = pd.DataFrame(rows); d["xb"] = d["net"] - d["bench"]; d["xc"] = d["net"] - d["cmean"]
        return d, skipped

    rng = np.random.default_rng(SEED)

    def fmt_ci(vals, months):
        if len(vals) == 0: return "n/a"
        v = np.asarray(vals, float); m = np.asarray(months)
        lo, hi, _ = boot_ci(v, m, rng); mu = np.nanmean(v)
        return f"{mu*100:+.2f} [{lo*100:+.2f}, {hi*100:+.2f}]"

    def row(label, d):
        if len(d) == 0: return f"| {label} | 0 | 0 | | | | | | | |"
        return (f"| {label} | {len(d)} | {d.stock.nunique()} | {d.net.mean()*100:+.2f} | {d.net.median()*100:+.2f} | "
                f"{(d.net > 0).mean()*100:.0f}% | {d.R.mean():+.2f} | {d.held.mean():.1f} | "
                f"{fmt_ci(d.xb.to_numpy(), d.month.to_numpy())} | {fmt_ci(d.xc.to_numpy(), d.month.to_numpy())} |")

    HDR = ["| sample | n | stocks | mean net % | median % | win | mean R | hold | excess vs universe % [95% CI] | excess vs control % [95% CI] |",
           "|---|---|---|---|---|---|---|---|---|---|"]

    def ctrl_row(label, d):
        es = sorted(d.e.unique()); arr = [control(e) for e in es]; arr = [a for a in arr if a is not None]
        if not arr: return f"| {label} | 0 | | | | | | | | |"
        a = np.vstack(arr)
        return (f"| {label} | {len(a)} | | {a[:,0].mean()*100:+.2f} | {np.median(a[:,0])*100:+.2f} | {(a[:,0] > 0).mean()*100:.0f}% | "
                f"{a[:,1].mean():+.2f} | {a[:,2].mean():.1f} | | |")

    names = {"1": "IDEA 1 FOREIGN ACCUMULATION", "2": "IDEA 2 WASHOUT RECOVERY", "3": "IDEA 3 STRONG SECTOR IN A WEAK MARKET",
             "4": "IDEA 4 LEADERS THAT HELD"}
    vnames = {"1": "variant: breadth above 40%", "2": "variant: close above 200-day average (100 if short)",
              "3": "variant: market breadth ABOVE 50%", "4": "variant: plus 60-session return in top quintile"}
    summary = []; res = {}
    for k in "1234":
        P(f"\n### {names[k]}")
        d, sk = run(sg[k]); dv, skv = run(sg[k + "v"]); res[k] = (d, dv)
        P(f"skipped (main): {sk}")
        P(f"raw signal stock-days: {int(sg[k].to_numpy().sum())} on {int(sg[k].any(axis=1).sum())} dates; "
          f"variant: {int(sg[k+'v'].to_numpy().sum())} on {int(sg[k+'v'].any(axis=1).sum())} dates; "
          f"trades main {len(d)}, variant {len(dv)}; control sims main {sum(len(control(e)) for e in d.e.unique() if control(e) is not None) if len(d) else 0}")
        P("\n".join(HDR))
        for lab, dd in (("in-sample", d[~d.oos] if len(d) else d), ("out-of-sample", d[d.oos] if len(d) else d)): P(row(lab, dd))
        for lab, dd in (("variant in-sample", dv[~dv.oos] if len(dv) else dv), ("variant out-of-sample", dv[dv.oos] if len(dv) else dv)): P(row(lab, dd))
        for lab, dd in (("control in-sample", d[~d.oos] if len(d) else d), ("control out-of-sample", d[d.oos] if len(d) else d)): P(ctrl_row(lab, dd))
        P(f"\nby entry year (main):\n")
        P("| year | n | stocks | mean net % | mean R | excess vs universe % | excess vs control % |"); P("|---|---|---|---|---|---|---|")
        for y in sorted(set(idx.year)):
            dy = d[d.year == y] if len(d) else d
            if len(dy) == 0: P(f"| {y} | 0 | 0 | | | | |"); continue
            P(f"| {y} | {len(dy)} | {dy.stock.nunique()} | {dy.net.mean()*100:+.2f} | {dy.R.mean():+.2f} | {dy.xb.mean()*100:+.2f} | {dy.xc.mean()*100:+.2f} |")
        if len(d) and d.oos.any():
            b = d[d.oos]; mm = b.groupby("month").net.sum().idxmax()
            P(f"\nOOS entry months: {b.month.nunique()}; best month {mm} ({(b.month == mm).sum()} trades); mean net without it "
              f"{b[b.month != mm].net.mean()*100:+.2f}%, excess vs control without it {b[b.month != mm].xc.mean()*100:+.2f}%")
        if k == "1":
            P("\nidea 1 by market breadth at the signal close (main design):\n")
            P("| breadth band | n all | mean net % all | excess vs control % all | n OOS | mean net % OOS | excess vs control % OOS |"); P("|---|---|---|---|---|---|---|")
            for lab, lo_, hi_ in (("< 35%", 0, .35), ("35-50%", .35, .5), ("above 50%", .5, 1.01)):
                x = d[(d.br >= lo_) & (d.br < hi_)]; xo = x[x.oos]
                P(f"| {lab} | {len(x)} | {x.net.mean()*100:+.2f} | {x.xc.mean()*100:+.2f} | {len(xo)} | {xo.net.mean()*100:+.2f} | {xo.xc.mean()*100:+.2f} |")
        if len(d) and d.oos.any() and (~d.oos).any():
            a, b = d[~d.oos], d[d.oos]
            lo, hi, pz = boot_ci(b.xc.to_numpy(), b.month.to_numpy(), rng)
            passed = (b.net.mean() > 0.015 and len(b) >= 40 and a.net.mean() > 0 and b.xc.mean() > 0 and (lo + hi) / 2 > 0)
            summary.append((k, len(a), a.net.mean(), len(b), b.net.mean(), b.R.mean(), b.xc.mean(), lo, hi, passed))
        else: summary.append((k, len(d[~d.oos]) if len(d) else 0, np.nan, len(d[d.oos]) if len(d) else 0, np.nan, np.nan, np.nan, np.nan, np.nan, False))
    P("\n### PASS TABLE (main design; pass = OOS mean net > +1.5%, OOS n >= 40, IS mean net > 0, OOS excess vs control > 0 with interval midpoint > 0)")
    P("| idea | IS n | IS mean net % | OOS n | OOS mean net % | OOS mean R | OOS excess vs control % | CI lo | CI hi | pass |"); P("|---|---|---|---|---|---|---|---|---|---|")
    for s in summary:
        P(f"| {s[0]} | {s[1]} | {s[2]*100:+.2f} | {s[3]} | {s[4]*100:+.2f} | {s[5]:+.2f} | {s[6]*100:+.2f} | {s[7]*100:+.2f} | {s[8]*100:+.2f} | {s[9]} |")
    # ---- regimes
    P("\n### REGIMES: share of sessions by market breadth band, per year")
    P("| year | sessions | breadth < 20% | 20-35% | 35-50% | above 50% | washout condition (idea 2 market leg) | median breadth |"); P("|---|---|---|---|---|---|---|---|")
    b = br.dropna(); m2 = sg["mkt2"].reindex(b.index)
    for y in sorted(set(b.index.year)):
        s = b[b.index.year == y]; n = len(s)
        P(f"| {y} | {n} | {(s<.2).mean():.0%} | {((s>=.2)&(s<.35)).mean():.0%} | {((s>=.35)&(s<.5)).mean():.0%} | {(s>.5).mean():.0%} | {m2[s.index].mean():.0%} | {s.median():.0%} |")
    s = b; P(f"| all | {len(s)} | {(s<.2).mean():.0%} | {((s>=.2)&(s<.35)).mean():.0%} | {((s>=.35)&(s<.5)).mean():.0%} | {(s>.5).mean():.0%} | {m2.mean():.0%} | {s.median():.0%} |")
    P(f"\nlatest breadth {br.iloc[-1]:.1%} on {idx[-1].date()}; in-sample = sessions up to {idx[cut-1].date()}, out-of-sample from {idx[cut].date()}")
    P("\n### SIGNAL DATES per idea (raw signal, stock-days / distinct dates), main and variant")
    P("| idea | main stock-days | main dates | variant stock-days | variant dates | trades main IS/OOS | trades variant IS/OOS | main signals on the last session |"); P("|---|---|---|---|---|---|---|---|")
    for k in "1234":
        d, dv = res[k]
        P(f"| {k} | {int(sg[k].to_numpy().sum())} | {int(sg[k].any(axis=1).sum())} | {int(sg[k+'v'].to_numpy().sum())} | {int(sg[k+'v'].any(axis=1).sum())} | "
          f"{int((~d.oos).sum()) if len(d) else 0}/{int(d.oos.sum()) if len(d) else 0} | {int((~dv.oos).sum()) if len(dv) else 0}/{int(dv.oos.sum()) if len(dv) else 0} | {int(sg[k].iloc[-1].sum())} |")
    txt = "\n".join(lines)
    open(out, "w").write(txt) if out else print(txt)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
