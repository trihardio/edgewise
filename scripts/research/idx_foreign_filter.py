# ruff: noqa  (exploratory research script, kept as the record of what was tested)
"""Event study 2026-11-26: does foreign net buying improve the entry signals of the core IDX swing strategies?

Run:  .venv/bin/python scripts/research/idx_foreign_filter.py [out.md]
Every parameter is fixed below and was fixed before any result was seen. No tuning. One declared robustness check (F60),
one confound check (size halves). Trade simulator, bootstrap and foreign construction are copied from idx_new_ideas.py.
Reading: vault/30-Research/2026-11-26 Foreign flow as a filter on IDX trend entries.md
Not modelled: tick size, daily price limits (auto-rejection), lot size.
Data units: fbuy / fsell are SHARES; foreign net value = (fbuy - fsell) * raw_close (unadjusted).
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgewise.research import stock

COST = 0.006
HOLD = 60
ATR_N, ATR_K = 14, 3.0
MIN_HOLD_TREND = 5
IS_SHARE, NBOOT, SEED = 0.70, 2000, 7
FTH = 0.05
GROUPS = ("acc", "neu", "dist")


def first(mask):
    k = np.flatnonzero(mask)
    return int(k[0]) if len(k) else len(mask)


def sim(o, h, l, c, ma, e, atr):
    """One trade, entry at open of session e. Returns (net, R, exit_abs_index, exit_type, sessions_held) or None."""
    entry = o[e]
    L = entry - ATR_K * atr
    if not (np.isfinite(entry) and np.isfinite(L) and L > 0 and entry > 0): return None
    n = HOLD
    lw, cw, mw = l[e:e + n], c[e:e + n], ma[e:e + n]
    if len(lw) < n: return None
    kS = first(lw <= L)
    jT = MIN_HOLD_TREND + first(cw[MIN_HOLD_TREND:n - 1] < mw[MIN_HOLD_TREND:n - 1])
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
    r = sim(o, h, l, c, ma, 1, 2.0); assert r[2] == 60 and r[3] == "c" and abs(r[0] + COST) < 1e-12 and r[4] == 60, r
    o2 = o.copy(); l2 = l.copy(); o2[4] = 90; l2[4] = 89
    r = sim(o2, h, l2, c, ma, 1, 2.0); assert r[2] == 4
    assert abs(r[0] - (90 / 100 - 1 - COST)) < 1e-12 and r[4] == 4, r
    l3 = l.copy(); l3[6] = 93
    r = sim(o, h, l3, c, ma, 1, 2.0); assert r[2] == 6 and abs(r[0] - (94 / 100 - 1 - COST)) < 1e-12, r
    c4 = c.copy(); c4[5] = 80
    r = sim(o, h, l, c4, ma, 1, 2.0); assert r[3] == "c" and r[2] == 60, r
    c5 = c.copy(); c5[6] = 80; o5 = o.copy(); o5[7] = 97
    r = sim(o5, h, l, c5, ma, 1, 2.0); assert r[2] == 7 and r[3] == "o" and abs(r[0] - (-0.03 - COST)) < 1e-12 and r[4] == 6, r
    l6 = l.copy(); l6[6] = 90
    r = sim(o5, h, l6, c5, ma, 1, 2.0); assert r[2] == 6 and r[3] == "c", r


def build(p, liq):
    """Signals from bars closed at t only. Pure function of the panel so it can be causality-tested."""
    C, V = p["close"], p["value"]
    ma50 = C.rolling(50, min_periods=50).mean(); ma200 = C.rolling(200, min_periods=200).mean()
    ma100 = C.rolling(100, min_periods=100).mean()
    ok = ma50.notna() & C.notna()
    br = ((C > ma50) & ok).sum(axis=1) / ok.sum(axis=1).where(ok.sum(axis=1) > 0)
    B = lambda s: pd.DataFrame(np.repeat(s.fillna(False).to_numpy(bool)[:, None], C.shape[1], axis=1), index=C.index, columns=C.columns)
    # HIGH250: highest close of last 250; the prior 250-session high (ending 20 sessions earlier) not exceeded in the
    # 19 sessions between (t-19..t-1); 50 > 200 average
    hi250 = C.rolling(250, min_periods=250).max()
    prior = C.shift(20).rolling(250, min_periods=250).max()
    between = C.shift(1).rolling(19, min_periods=19).max()
    s250 = (C >= hi250) & (between <= prior) & (ma50 > ma200)
    # HIGH60B
    hi60 = C.rolling(60, min_periods=60).max()
    malong = ma200.fillna(ma100)
    s60 = (C >= hi60) & (C > malong) & B(br > 0.50)
    fnet = (p["fbuy"] - p["fsell"]) * p["raw_close"]
    out = {"H250": s250.fillna(False) & liq, "H60B": s60.fillna(False) & liq, "br": br, "ma50": ma50,
           "short200": ma200.isna() & ma100.notna()}
    for n in (20, 60):
        fs = fnet.rolling(n, min_periods=n).sum(); vs = V.rolling(n, min_periods=n).sum()
        out[f"F{n}"] = fs / vs.where(vs > 0)
    out["med20"] = V.rolling(20, min_periods=20).median()
    return out


def causality_check(p, liq):
    k = 900
    cut = {key: v.iloc[:k] for key, v in p.items() if isinstance(v, pd.DataFrame) and len(v) == len(p["close"])}
    a = build(cut, liq.iloc[:k]); b = build(p, liq)
    for key in ("H250", "H60B", "short200"):
        assert a[key].equals(b[key].iloc[:k]), f"look-ahead in {key}"
    for key in ("F20", "F60", "med20", "ma50"):
        assert np.allclose(a[key].to_numpy(float), b[key].iloc[:k].to_numpy(float), equal_nan=True), f"look-ahead in {key}"
    assert np.allclose(a["br"].to_numpy(float), b["br"].iloc[:k].to_numpy(float), equal_nan=True)


def diff_ci(vals, months, gmask):
    """Mean(group) - mean(all), 95% interval resampling entry months with replacement. Returns (diff, lo, hi)."""
    ok = np.isfinite(vals); vals, months, gmask = vals[ok], months[ok], gmask[ok]
    if gmask.sum() < 2: return (np.nan, np.nan, np.nan)
    u, inv = np.unique(months, return_inverse=True)
    Sa = np.bincount(inv, weights=vals, minlength=len(u)); Na = np.bincount(inv, minlength=len(u)).astype(float)
    Sg = np.bincount(inv, weights=vals * gmask, minlength=len(u)); Ng = np.bincount(inv, weights=gmask.astype(float), minlength=len(u))
    rng = np.random.default_rng(SEED)
    ix = rng.integers(0, len(u), (NBOOT, len(u)))
    na, ng = Na[ix].sum(1), Ng[ix].sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        ds = Sg[ix].sum(1) / ng - Sa[ix].sum(1) / na
    ds = ds[np.isfinite(ds)]
    lo, hi = np.percentile(ds, [2.5, 97.5])
    return vals[gmask].mean() - vals.mean(), lo, hi


def main(out):
    selftest()
    ctx = stock.context(); p = ctx.p
    O, H, Lo, C = (p[k] for k in ("open", "high", "low", "close"))
    liq = ctx.f["liquid"].reindex_like(C).fillna(False).astype(bool)
    known = p["open_known"].reindex_like(C).fillna(False).astype(bool)
    causality_check(p, liq)
    sg = build(p, liq)
    T = len(C); cut = int(IS_SHARE * T); idx = C.index
    tr = np.maximum(np.maximum((H - Lo).to_numpy(), (H - C.shift()).abs().to_numpy()), (Lo - C.shift()).abs().to_numpy())
    atr = pd.DataFrame(tr, index=C.index, columns=C.columns).rolling(ATR_N, min_periods=ATR_N).mean().to_numpy(float)
    oT, hT, lT, cT = (np.ascontiguousarray(x.to_numpy(float).T) for x in (O, H, Lo, C))
    maT = np.ascontiguousarray(sg["ma50"].to_numpy(float).T)
    kn = known.to_numpy(); tick = C.columns.to_numpy()
    F20, F60 = sg["F20"].to_numpy(float), sg["F60"].to_numpy(float)
    rank = sg["med20"].where(liq).rank(axis=1, pct=True).to_numpy(float)
    short200 = sg["short200"].to_numpy(bool)
    lines = []; P = lines.append
    P(f"panel {idx[0].date()} to {idx[-1].date()}, {T} sessions, {C.shape[1]} stocks; in-sample entries before session {cut} ({idx[cut].date()}), out-of-sample from then.")
    fb = p["fbuy"]
    P(f"units check: median (fbuy*raw_close)/value on liquid cells = {((fb * p['raw_close']) / p['value']).where(liq).stack().median():.2f}")
    P("foreign figure present on liquid stock-days by year: " + ", ".join(
        f"{y}: {fb[idx.year == y].where(liq[idx.year == y]).notna().sum().sum() / liq[idx.year == y].sum().sum():.0%}" for y in sorted(set(idx.year))))

    def run(S):
        S = S.to_numpy(); rows = []; sk = dict(open_unknown=0, window=0, bad=0, locked=0)
        for j in range(S.shape[1]):
            lock = -1
            for t in np.flatnonzero(S[:, j]):
                e = t + 1
                if e <= lock: sk["locked"] += 1; continue
                if e + HOLD > T: sk["window"] += 1; continue
                if not kn[e, j]: sk["open_unknown"] += 1; continue
                a = atr[t, j]
                r = sim(oT[j], hT[j], lT[j], cT[j], maT[j], e, a) if np.isfinite(a) else None
                if r is None: sk["bad"] += 1; continue
                net, R, x, typ, held = r; lock = x
                rows.append(dict(stock=tick[j], t=t, e=e, net=net, R=R, held=held, oos=e >= cut, year=idx[e].year,
                                 month=idx[e].strftime("%Y-%m"), f20=F20[t, j], f60=F60[t, j], top=rank[t, j] > 0.5,
                                 s200=short200[t, j]))
        return pd.DataFrame(rows), sk

    def grp(f):
        return np.where(f >= FTH, "acc", np.where(f <= -FTH, "dist", "neu"))

    def table(d, fcol, label):
        """rows per sample: all + 3 groups. Returns (lines, stats dict[(sample, group)] -> (n, mean, diff, lo, hi))."""
        d = d[np.isfinite(d[fcol])].copy(); d["g"] = grp(d[fcol].to_numpy())
        res = {}; L = [f"| {label} | group | n | stocks | mean net % | median % | win | mean R | diff vs all, pp [95% CI] |", "|---|---|---|---|---|---|---|---|---|"]
        for sname, dd in (("IS", d[~d.oos]), ("OOS", d[d.oos])):
            for g in ("all",) + GROUPS:
                x = dd if g == "all" else dd[dd.g == g]
                if len(x) == 0:
                    L.append(f"| {sname} | {g} | 0 | 0 | | | | | |"); res[(sname, g)] = (0, np.nan, np.nan, np.nan, np.nan); continue
                if g == "all": ds = ""; dif = (np.nan,) * 3
                else:
                    dif = diff_ci(dd.net.to_numpy(), dd.month.to_numpy(), (dd.g == g).to_numpy())
                    ds = f"{dif[0]*100:+.2f} [{dif[1]*100:+.2f}, {dif[2]*100:+.2f}]"
                L.append(f"| {sname} | {g} | {len(x)} | {x.stock.nunique()} | {x.net.mean()*100:+.2f} | {x.net.median()*100:+.2f} | "
                         f"{(x.net > 0).mean()*100:.0f}% | {x.R.mean():+.2f} | {ds} |")
                res[(sname, g)] = (len(x), x.net.mean(), *dif)
        return L, res

    def verdict(res):
        a_is, a_oos, al_is, al_oos = res[("IS", "acc")], res[("OOS", "acc")], res[("IS", "all")], res[("OOS", "all")]
        d_is, d_oos = res[("IS", "dist")], res[("OOS", "dist")]
        acc = (a_is[0] >= 30 and a_oos[0] >= 30 and a_is[1] > al_is[1] and a_oos[1] > al_oos[1] and (a_oos[3] + a_oos[4]) / 2 > 0)
        dis = (d_is[0] >= 30 and d_oos[0] >= 30 and d_is[1] < al_is[1] and d_oos[1] < al_oos[1] and (d_oos[3] + d_oos[4]) / 2 < 0)
        return acc, dis

    summary = []; trades = {}
    for k in ("H250", "H60B"):
        d, sk = run(sg[k]); trades[k] = d
        P(f"\n## {k}: raw signal stock-days {int(sg[k].to_numpy().sum())} on {int(sg[k].any(axis=1).sum())} dates; trades {len(d)}; skipped {sk}")
        P(f"trades with no F20: {int((~np.isfinite(d.f20)).sum())}; no F60: {int((~np.isfinite(d.f60)).sum())}; "
          f"using the 100-session average (fewer than 200 sessions): {int(d.s200.sum())} ({d.s200.mean():.1%})")
        for fcol, tag in (("f20", "MAIN F20"), ("f60", "ROBUSTNESS F60")):
            L, res = table(d, fcol, tag); P(f"\n### {k} {tag}"); P("\n".join(L))
            acc, dis = verdict(res); P(f"PASS accumulating filter: {acc}; PASS avoid distributing: {dis}")
            summary.append((k, tag, acc, dis))
        # by calendar year (F20)
        dd = d[np.isfinite(d.f20)].copy(); dd["g"] = grp(dd.f20.to_numpy())
        P(f"\n### {k} by entry year (F20): n / mean net %")
        P("| year | all | acc | neutral | dist |"); P("|---|---|---|---|---|")
        for y in sorted(set(dd.year)):
            r = dd[dd.year == y]; cells = []
            for g in (None,) + GROUPS:
                x = r if g is None else r[r.g == g]
                cells.append(f"{len(x)} / {x.net.mean()*100:+.2f}" if len(x) else "0 / -")
            P(f"| {y} | " + " | ".join(cells) + " |")
        # confound: halves, F20
        for half, nm in ((True, "TOP half by 20-session median value"), (False, "BOTTOM half")):
            L, res = table(d[d.top == half], "f20", nm); P(f"\n### {k} CONFOUND {nm} (F20)"); P("\n".join(L))
            acc, dis = verdict(res); P(f"PASS accumulating filter inside this half: {acc}; avoid distributing: {dis}")
            summary.append((k, "half " + ("top" if half else "bottom"), acc, dis))
        P(f"\nfraction of the signal's F20-valid trades in top half: {d[np.isfinite(d.f20)].top.mean():.0%}; "
          f"mean F20 top {d[d.top].f20.mean():+.3f} vs bottom {d[~d.top].f20.mean():+.3f}")
    P("\n## SUMMARY")
    for s in summary: P(f"{s[0]} | {s[1]} | accumulating filter pass={s[2]} | avoid distributing pass={s[3]}")
    txt = "\n".join(lines)
    if out: open(out, "w").write(txt)
    print(txt if not out else f"wrote {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
