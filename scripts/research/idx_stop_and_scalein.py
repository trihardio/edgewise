# ruff: noqa  (exploratory research script, kept as the record of what was tested)
"""Event study 2026-11-26: stop on a CLOSE vs stop on a TOUCH, and scale-in vs single entry, on IDX daily bars.

Run:  .venv/bin/python scripts/research/idx_stop_and_scalein.py [out.md]
Parameters are fixed below and were fixed before any result was seen. Writes markdown tables to out.md (default stdout).
See vault/30-Research/2026-11-26 Stop on close and scale-in on IDX.md for the reading.
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgewise.research import stock

COST = 0.006          # 0.40% fees + 2 x 10 bps slippage, per round trip, charged on every tranche
HOLD = 60             # time exit at the close of session entry+60
ATR_N, ATR_K = 14, 0.5
RR = 2.0              # variant target: entry + RR * (entry - L)
STEPS = (0.04, 0.08)  # scale-in bids below the first fill
GATE = 0.10           # skip if L is not at least this far below the first fill
STEPS_V, GATE_V = (0.02, 0.04), 0.05   # declared variant for question 2 (the main gate was foreseen to bind)
IS_SHARE, NBOOT, SEED = 0.70, 2000, 7


def first(mask):
    """index of the first True, or len(mask) if none."""
    k = np.flatnonzero(mask)
    return int(k[0]) if len(k) else len(mask)


def sim(o, h, l, c, e, L, rule, target=None):
    """One trade entered at the open of session e, same L for every rule.
    Returns (net return, session index of exit after entry, stopped, hit target)."""
    n = HOLD + 1
    ow, hw, lw, cw = o[e:e + n], h[e:e + n], l[e:e + n], c[e:e + n]
    entry = ow[0]
    kT = first(hw >= target) if target is not None else n
    if rule == "touch":
        kS = first(lw <= L); exit_k, stop = kS, True
        px = min(L, ow[kS]) if kS < n else None
    elif rule == "close":
        kc = first(cw[:HOLD] < L)           # day kc closes below L -> exit at the open of day kc+1
        kS = kc + 1 if kc < HOLD else n
        px = ow[kS] if kS < n else None
    else:
        kS, px = n, None
    # target fills intraday: before a close stop can act, after nothing; for a touch stop the stop wins a tie
    tgt_first = (kT < n) and ((kT < kS) if rule == "touch" else (kT <= kS - 1 if rule == "close" else True))
    if tgt_first:
        return max(target, ow[kT]) / entry - 1 - COST, kT, False, True
    if kS < n:
        return px / entry - 1 - COST, kS, True, False
    last = cw[~np.isnan(cw)]
    return last[-1] / entry - 1 - COST, HOLD, False, False


def sim_scale(o, h, l, c, e, L, rule, steps):
    """Scale-in: 1 unit at the open of e, 1 unit per resting bid at first*(1-step), filled from session e+1 on, only before
    an exit. Returns (pnl in units, units deployed, stopped, tranches filled). steps=() is a single entry (1 unit)."""
    f1 = o[e]; bids = [f1 * (1 - s) for s in steps]; fills = [f1]; pending = False
    for k in range(HOLD + 1):
        d = e + k
        if rule == "close" and pending:
            px = o[d]; stopped = True; break
        if k >= 1:
            for b in list(bids):
                if l[d] <= b: fills.append(min(b, o[d])); bids.remove(b)   # a gap below the bid fills at the open
        if rule == "touch" and l[d] <= L:   # the bids sit above L, so a fall to L passes them first
            px = min(L, o[d]); stopped = True; break
        if k == HOLD:
            cw = c[e:e + HOLD + 1]; px = cw[~np.isnan(cw)][-1]; stopped = False; break
        if rule == "close" and c[d] < L: pending = True
    pnl = sum(px / f - 1 - COST for f in fills)
    return pnl, len(fills), stopped, len(fills)


def selftest():
    """Hand-built path: closes below L on day 2 but recovers; low touches L on day 1."""
    n = HOLD + 3
    o = np.full(n, 100.0); h = np.full(n, 101.0); l = np.full(n, 99.0); c = np.full(n, 100.0)
    L = 95.0
    l[1] = 94.0                     # touch on day 1 (e=0 is entry day), close fine
    c[2] = 94.0; o[3] = 96.0        # close below L on day 2 -> exit at open of day 3
    t = sim(o, h, l, c, 0, L, "touch"); k = sim(o, h, l, c, 0, L, "close"); z = sim(o, h, l, c, 0, L, "none")
    assert abs(t[0] - (95 / 100 - 1 - COST)) < 1e-12 and t[1] == 1 and t[2], t
    assert abs(k[0] - (96 / 100 - 1 - COST)) < 1e-12 and k[1] == 3 and k[2], k
    assert abs(z[0] - (100 / 100 - 1 - COST)) < 1e-12 and z[1] == HOLD and not z[2], z
    o2 = o.copy(); o2[1] = 90.0     # gap open below L: touch exits at the open
    assert abs(sim(o2, h, l, c, 0, L, "touch")[0] - (90 / 100 - 1 - COST)) < 1e-12
    h2 = h.copy(); h2[1] = 110.0    # target 110 and stop both on day 1: stop first for touch
    assert sim(o, h2, l, c, 0, L, "touch", target=110.0)[2]
    assert sim(o, h2, l, c, 0, L, "none", target=110.0)[3]
    # scale-in: low reaches the 4% bid on day 1 and L never; the 8% bid unfilled
    l3 = np.full(n, 99.0); l3[1] = 95.5
    s = sim_scale(o, h, l3, c, 0, 80.0, "touch", STEPS)
    assert s[1] == 2 and abs(s[0] - ((100 / 100 - 1 - COST) + (100 / 96 - 1 - COST))) < 1e-12, s


def main(out):
    selftest()
    ctx = stock.context(); p = ctx.p
    O, H, Lo, C = (p[k] for k in ("open", "high", "low", "close"))
    liq = ctx.f["liquid"].reindex_like(C).fillna(False).astype(bool)
    known = p["open_known"].reindex_like(C).fillna(False).astype(bool)
    T = len(C); cut = int(IS_SHARE * T); idx = C.index
    ma200 = C.rolling(200, min_periods=200).mean(); ma100 = C.rolling(100, min_periods=100).mean()
    ma = ma200.fillna(ma100); ma50 = C.rolling(50, min_periods=50).mean()
    tr = np.maximum(np.maximum((H - Lo).to_numpy(), (H - C.shift()).abs().to_numpy()), (Lo - C.shift()).abs().to_numpy())
    atr = pd.DataFrame(tr, index=C.index, columns=C.columns).rolling(ATR_N, min_periods=ATR_N).mean()
    low20 = Lo.rolling(20, min_periods=20).min()
    sig = {"BREAKOUT": (C >= C.rolling(60, min_periods=60).max()) & (C > ma) & liq,
           "PULLBACK": (C > ma) & (C <= 1.05 * low20) & (ma50 > ma50.shift(20)) & liq}
    Lv = (low20 - ATR_K * atr)
    breadth = (C > ma50).astype(float).where(ma50.notna()).mean(axis=1)
    o_, h_, l_, c_ = (x.to_numpy(float) for x in (O, H, Lo, C))
    kn = known.to_numpy(); Lv_ = Lv.to_numpy(float); ma_ = ma.to_numpy(float); m200 = ma200.notna().to_numpy()
    liq_ = liq.to_numpy(); tick = C.columns.to_numpy()
    # benchmark: equal-weight liquid universe (liquid at the decision day), open of e to close of e+60, net of COST
    bench = np.full(T, np.nan)
    for e in range(1, T - HOLD):
        r = c_[e + HOLD] / o_[e] - 1 - COST; m = liq_[e - 1] & np.isfinite(r)
        if m.sum() >= 20: bench[e] = r[m].mean()
    rows, rows_s = [], []
    skipped = {"open_unknown": 0, "window_incomplete": 0, "bad_L": 0}
    for name, S in sig.items():
        S = S.to_numpy()
        for j in range(S.shape[1]):
            t = 0; lock = -1
            for t in np.flatnonzero(S[:, j]):
                if t < lock: continue
                e = t + 1
                if e + HOLD > T - 1: skipped["window_incomplete"] += 1; continue
                L = Lv_[t, j]
                if not (np.isfinite(L) and L > 0) or not np.isfinite(o_[e, j]): skipped["bad_L"] += 1; continue
                if not kn[e, j]: skipped["open_unknown"] += 1; continue
                lock = e + HOLD                      # one open trade per stock and signal; same entries for every exit rule
                oj, hj, lj, cj = o_[:, j], h_[:, j], l_[:, j], c_[:, j]
                entry = oj[e]; tgt = entry + RR * (entry - L)
                rec = dict(sig=name, stock=tick[j], t=t, e=e, date=idx[e], oos=e >= cut, month=idx[e].strftime("%Y-%m"),
                           year=idx[e].year, br=breadth.iloc[t], ma100=not m200[t, j], bench=bench[e],
                           riskpct=(entry - L) / entry)
                for rule in ("touch", "close", "none"):
                    for tg, tag in ((None, ""), (tgt, "_T")):
                        r, k, st, hit = sim(oj, hj, lj, cj, e, L, rule, tg)
                        rec[f"{rule}{tag}_r"], rec[f"{rule}{tag}_k"], rec[f"{rule}{tag}_s"] = r, k, st
                rows.append(rec)
                if name == "PULLBACK":
                    for vtag, steps, gate in (("", STEPS, GATE), ("V", STEPS_V, GATE_V)):
                        if (entry - L) / entry < gate: continue
                        rs = dict(rec, var=vtag)
                        for rule in ("touch", "close"):
                            for plan, st_ in (("single", ()), ("scale", steps)):
                                pnl, nunits, stopped, nf = sim_scale(oj, hj, lj, cj, e, L, rule, st_)
                                if plan == "single": pnl, nunits = pnl * 3, 3
                                rs[f"{rule}_{plan}_pnl"], rs[f"{rule}_{plan}_n"], rs[f"{rule}_{plan}_s"] = pnl, nunits, stopped
                                rs[f"{rule}_{plan}_filled"] = nf
                        rows_s.append(rs)
    D = pd.DataFrame(rows); Sx = pd.DataFrame(rows_s)
    w = open(out, "w") if out else sys.stdout
    def P(s=""): print(s, file=w)
    pc = lambda x: f"{100 * x:+.2f}"
    smp = lambda d: [("IS", d[~d.oos]), ("OOS", d[d.oos])]
    P(f"sessions {T} {idx[0].date()}..{idx[-1].date()}; IS = sessions 0..{cut - 1} ({idx[0].date()}..{idx[cut - 1].date()}), OOS from {idx[cut].date()}")
    P(f"trades: {len(D)}; skipped {skipped}; entries using the 100-session average: {D.ma100.mean():.1%}")
    P("benchmark mean over entry days (60-session open-to-close, net): %s%%" % pc(np.nanmean(bench)))
    # ---- table 1
    for tag, ttl in (("", "T1 main (time exit only plus stop rule)"), ("_T", "T1v variant: plus target 2R")):
        P(f"\n## {ttl}\n| signal | sample | rule | n | mean % | median % | win % | stopped % | avg loss stopped % | avg hold | bench % |\n|---|---|---|---|---|---|---|---|---|---|---|")
        for name in sig:
            for sn, d in smp(D[D.sig == name]):
                for rule in ("touch", "close", "none"):
                    r = d[f"{rule}{tag}_r"]; st = d[f"{rule}{tag}_s"]
                    al = pc(r[st].mean()) if st.any() else "-"
                    P(f"| {name} | {sn} | {rule} | {len(d)} | {pc(r.mean())} | {pc(r.median())} | {100 * (r > 0).mean():.0f} | "
                      f"{100 * st.mean():.0f} | {al} | {d[f'{rule}{tag}_k'].mean():.1f} | {pc(d.bench.mean())} |")
    # ---- table 2 and 3: paired close - touch, clustered bootstrap by entry month
    rng = np.random.default_rng(SEED)
    def boot(d, col):
        if len(d) < 5: return float("nan"), float("nan")
        g = d.groupby("month")[col].agg(["sum", "count"]); S_, N_ = g["sum"].to_numpy(), g["count"].to_numpy()
        ii = rng.integers(0, len(g), (NBOOT, len(g)))
        m = S_[ii].sum(1) / N_[ii].sum(1)
        return np.percentile(m, 2.5), np.percentile(m, 97.5)
    D["diff"] = D.close_r - D.touch_r; D["diff_T"] = D.close_T_r - D.touch_T_r
    for col, ttl in (("diff", "T2 close minus touch, per trade"), ("diff_T", "T2v variant with target")):
        P(f"\n## {ttl}\n| signal | sample | n | mean pp | median pp | 95% CI (month-clustered) | share differ % |\n|---|---|---|---|---|---|---|")
        for name in sig:
            for sn, d in smp(D[D.sig == name]):
                lo, hi = boot(d, col)
                P(f"| {name} | {sn} | {len(d)} | {pc(d[col].mean())} | {pc(d[col].median())} | {pc(lo)} .. {pc(hi)} | {100 * (d[col].abs() > 1e-12).mean():.0f} |")
    D["bin"] = pd.cut(D.br, [-1, 0.35, 0.50, 2], labels=["<35%", "35-50%", ">50%"])
    P("\n## T3 close minus touch by breadth at entry (main rules)\n| signal | sample | breadth | n | mean pp | 95% CI | share differ % | touch mean % | close mean % |\n|---|---|---|---|---|---|---|---|---|")
    for name in sig:
        for sn, d in smp(D[D.sig == name]):
            for b in (">50%", "35-50%", "<35%"):
                x = d[d.bin == b]
                if not len(x): continue
                lo, hi = boot(x, "diff")
                P(f"| {name} | {sn} | {b} | {len(x)} | {pc(x['diff'].mean())} | {pc(lo)} .. {pc(hi)} | {100 * (x['diff'].abs() > 1e-12).mean():.0f} | {pc(x.touch_r.mean())} | {pc(x.close_r.mean())} |")
    # ---- table 4: tail
    P("\n## T4 realised loss of stopped trades (loss = -net return, %)\n| signal | sample | rule | n stopped | median | p90 | p99 | worst |\n|---|---|---|---|---|---|---|---|")
    for name in sig:
        for sn, d in smp(D[D.sig == name]):
            for rule in ("touch", "close"):
                x = -100 * d.loc[d[f"{rule}_s"], f"{rule}_r"]
                if len(x) == 0: continue
                P(f"| {name} | {sn} | {rule} | {len(x)} | {x.median():.1f} | {x.quantile(.9):.1f} | {x.quantile(.99):.1f} | {x.max():.1f} |")
    # ---- table 5: scale-in
    for vtag, ttl in (("", "T5 scale-in, PULLBACK, steps 4%/8%, gate 10%"), ("V", "T5v variant steps 2%/4%, gate 5%")):
        P(f"\n## {ttl}\n| sample | rule | plan | n | mean % deployed | mean % intended (3 units) | T2 filled % | T3 filled % | stopped % | avg loss stopped % (deployed) |\n|---|---|---|---|---|---|---|---|---|---|")
        X = Sx[Sx["var"] == vtag] if len(Sx) else Sx
        for sn, d in (("IS", X[~X.oos]), ("OOS", X[X.oos]), ("ALL", X)) if len(X) else ():
            for rule in ("touch", "close"):
                for plan in ("single", "scale"):
                    dep = d[f"{rule}_{plan}_pnl"] / d[f"{rule}_{plan}_n"]; inten = d[f"{rule}_{plan}_pnl"] / 3
                    f = d[f"{rule}_{plan}_filled"]; st = d[f"{rule}_{plan}_s"]
                    P(f"| {sn} | {rule} | {plan} | {len(d)} | {pc(dep.mean())} | {pc(inten.mean())} | "
                      f"{100 * (f >= 2).mean() if plan == 'scale' else float('nan'):.0f} | {100 * (f >= 3).mean() if plan == 'scale' else float('nan'):.0f} | "
                      f"{100 * st.mean():.0f} | {pc(dep[st].mean()) if st.any() else '-'} |")
    # ---- table 6: sanity
    P("\n## T6 trades per entry year\n| signal | " + " | ".join(str(y) for y in sorted(D.year.unique())) + " |\n|---|" + "---|" * D.year.nunique())
    for name in sig:
        cnt = D[D.sig == name].year.value_counts()
        P(f"| {name} | " + " | ".join(str(int(cnt.get(y, 0))) for y in sorted(D.year.unique())) + " |")
    sc = D.stock.value_counts(); P(f"\nstocks above 3% of all {len(D)} trades: " + (", ".join(f"{k} {100 * v / len(D):.1f}%" for k, v in sc.items() if v / len(D) > 0.03) or "none"))
    P(f"top 5 stocks: " + ", ".join(f"{k} {100 * v / len(D):.1f}%" for k, v in sc.head(5).items()) + f"; distinct stocks {D.stock.nunique()}")
    P(f"median stop distance (entry-L)/entry: BREAKOUT {100 * D[D.sig == 'BREAKOUT'].riskpct.median():.1f}%, PULLBACK {100 * D[D.sig == 'PULLBACK'].riskpct.median():.1f}%; "
      f"PULLBACK passing the 10% gate: {len(Sx[Sx['var'] == ''])} of {(D.sig == 'PULLBACK').sum()}")
    P(f"months in sample {D.month.nunique()}; trades with a NaN in the 60-session window are not excluded (stops skip NaN days)")
    if out: w.close(); D.to_csv(out + '.trades.csv', index=False)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
