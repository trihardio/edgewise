from port import *
import sys
o = []
def p(t, x): s = f"\n## {t}\n" + (x if isinstance(x, str) else x.to_string()); o.append(s); (H / f"out_{sys.argv[1]}.txt").write_text("\n".join(o))
HS = ("H0", "H50", "H50+")
def base():
    W = weights("R2", .2, S6, R); W.to_csv(H / "weights_r2.csv"); book("R2", .2).round(7).to_csv(H / "r2_daily.csv")
    p("R2 weights (units) by year, B 20%", W.groupby(W.index.year).mean().round(2)); p("R1 weights", weights("R1", .2, S6, R).pipe(lambda w: w.groupby(w.index.year).mean()).round(2))
    p("money used / IDX share of money", pd.DataFrame({"used": sum(W[n] * CAPU[n] for n in S6), "idx": sum(W[n] for n in S6[3:])}).pipe(lambda w: w.groupby(w.index.year).mean()).round(2))
    p("three rules, B 20%", pd.DataFrame({f"{r} {h}": row(book(r, .2, h=h)) for h in HS for r in ("R1", "R2", "R3")}).T)
    X = {r: book(r, .2) for r in ("R1", "R2", "R3")}
    for nm, q in (("2021-23", slice("2021", "2023")), ("2024-26", slice("2024", "2026"))): p(nm, pd.DataFrame({r: stat(x[q]) for r, x in X.items()}).T.round(2))
    p("by year %", pd.DataFrame({r: ((1 + x).groupby(x.index.year).prod() - 1) * 100 for r, x in X.items()}).round(1).T)
    p("2x costs R2", pd.DataFrame({"R2 2x": row(book("R2", .2, ret=R2X, cost=2.)), "R3 2x": row(book("R3", .2, ret=R2X, cost=2.))}).T)
    p("3-month blocks, R2: dd 50/95, yr 5/95", str({h: [np.percentile(boot(book("R2", .2, h=h), 3)[k], q).round(1).tolist() for k, q in (("dd", (50, 95)), ("yr", (5, 95)))] for h in HS}))
    x = X["R2"]; p("R2 without its best 10 days", str(stat(x.drop(x.nlargest(10).index))))
    p("single sleeves", pd.DataFrame({f"{n} {h}": row(single(n, 1., h)) for h in ("H0", "H50+") for n in S6}).T)
def loo():
    p("leave one out, R2, B 20%", pd.DataFrame({f"{h} no {n}": row(book("R2", .2, [k for k in S6 if k != n], h)) for h in ("H0", "H50+") for n in S6}).T)
    p("groups", pd.DataFrame({f"{h} {t}": row(book("R2", .2, q, h)) for h in ("H0", "H50+") for t, q in (("crypto only", S6[:3]), ("IDX only", S6[3:]), ("flow+v10", ["flow", "v10"]), ("extended +hitA+v36", ALL))}).T)
def size():
    t = []; keep = {}
    for h in ("H0", "H50+"):
        for n in S6 + ["R1", "R2", "R3"]:
            fn = (lambda b, n=n: book(n, b, h=h)) if n[0] == "R" else (lambda b, n=n: single(n, b, h)); hi = 1.6 if n[0] == "R" else UMAX[n]
            for dd in (10, 15, 20, 25):
                b, lim = solve(fn, hi, dd); x = fn(b); s = stat(x); q = boot(x); keep[h, n, dd] = q; t.append(dict(h=h, what=n, dd95=dd, size=round(b, 3), at_limit=lim, yr=round(s["yr"], 1), sr=round(s["sr"], 2), med_yr=round(np.median(q["yr"]), 1), p5=round(np.percentile(q["yr"], 5), 1), dd_real=round(s["dd"], 1)))
    t = pd.DataFrame(t); t.to_csv(H / "sizing.csv", index=False)
    p("yearly return at a bootstrap 95% drawdown", t.pivot(index=["h", "what"], columns="dd95", values="yr")); p("size there (B for rules, units for sleeves)", t.pivot(index=["h", "what"], columns="dd95", values="size")); p("at limit", t.pivot(index=["h", "what"], columns="dd95", values="at_limit"))
    for h in ("H0", "H50+"):
        for r in ("R1", "R2", "R3"): p(f"{h} dd95 15%: share of paired paths where {r} earns more than", str({n: round(100 * (keep[h, r, 15]["yr"] > keep[h, n, 15]["yr"]).mean(), 1) for n in S6} | {"best of six in each path": round(100 * (keep[h, r, 15]["yr"] > np.max([keep[h, n, 15]["yr"] for n in S6], 0)).mean(), 1)}))
def caps():
    ALLC = ("alts", "majors", "idx", "openrisk", "halt"); t = {}
    for B in (.088, .2):
        t[f"B{B} no limits"] = row(book("R2", B, h="H50+")); t[f"B{B} no limits, H0"] = row(book("R2", B))
        for c in ("gross", "long"):
            t[f"B{B} all {c}"] = row(book("R2", B, h="H50+", caps=ALLC, count=c)); t[f"B{B} all {c}, H0"] = row(book("R2", B, caps=ALLC, count=c))
        for c in ALLC:
            for h in ("H50+", "H0"): t[f"B{B} only {c} {h}"] = row(book("R2", B, h=h, caps=(c,)))
    p("risk.yaml limits on R2 (H50+ unless H0)", pd.DataFrame(t).T)
def kelly():
    t = {}
    for h in ("H0", "H50", "H50+"):
        for n in S6 + ["R2"]:
            x = book("R2", .2, h=h) if n == "R2" else single(n, 1., h); L = np.arange(.05, 60, .05); v = x.to_numpy(); g = np.array([np.log1p(np.maximum(l * v, -.999)).mean() * 365 * 100 for l in L]); k = L[g.argmax()]
            d = lambda l: round(np.percentile(boot(x * l)["dd"], 95), 0); t[f"{h} {n}"] = dict(kelly=round(k, 1), growth=round(g.max(), 1), half_growth=round(np.interp(k / 2, L, g), 1), quarter=round(np.interp(k / 4, L, g), 1), dd95_full=d(k), dd95_half=d(k / 2), dd95_quarter=d(k / 4), dd95_eighth=d(k / 8), eighth=round(np.interp(k / 8, L, g), 1))
    p("Kelly: units of leverage on the sleeve (R2: times the B 20% book), log growth % a year, no limits", pd.DataFrame(t).T)
def final():
    from corr import load as _l
    fx = pd.read_csv(H / "cache/ecb.csv"); fx = fx.pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); fx.index = pd.DatetimeIndex(fx.index).tz_localize("UTC"); usd = (fx.USD / fx.IDR).reindex(R.index).ffill()    # dollars per rupiah
    fxr = usd.pct_change().fillna(0); p("rupiah in dollars, change a year 2021-26", str(round(100 * ((usd[DAYS[-1]] / usd[DAYS[0]]) ** (365 / len(DAYS)) - 1), 2)) + f"; last rate {1/usd.iloc[-1]:.0f} on {fx.index[-1].date()}; Rp 100m = ${1e8*usd.iloc[-1]:.0f}")
    t = {}; acc = {}
    def merge(parts):                       # accounts grow apart, no transfers
        e = sum(a * (1 + x).cumprod() for a, x in parts); return e.pct_change().fillna(e.iloc[0] - 1)
    for h in ("H0", "H50", "H50+"):
        r = cut(S6, h); lk = np.minimum(1, .05 / (4 * RK.loc[DAYS, "listing"]).clip(lower=1e-9)).shift(1).fillna(1)
        li, fl, ix = 4 * lk * r.loc[DAYS, "listing"], r.loc[DAYS, "flow"], .3 * r.loc[DAYS, "v10"] + .3 * r.loc[DAYS, "altv4"]
        t[f"{h} today, three equal accounts"] = row(merge([(1 / 3, li), (1 / 3, fl), (1 / 3, ix)]))
        for B in (.088, .13, .17): t[f"{h} R2 B {B}"] = row(book("R2", B, ret=r))
        for B in (.088, .17):
            W = weights("R2", B, S6, R); a = float(W[S6[3:]].sum(axis=1).mean()); wi = W[S6[3:]].div(a); wi = wi.div(wi.sum(axis=1).clip(lower=1), axis=0); wc = W[S6[:3]].div(1 - a); o_ = .5 * wc.flow + .1 * wc.listing; wc = wc.assign(gapA=np.minimum(1, (1 - o_).clip(lower=0)))
            t[f"{h} R2 B {B}, two accounts, IDX {a:.2f}, no transfers"] = row(merge([(a, run(wi, r, S6[3:])), (1 - a, run(wc, r, S6[:3]))]))
            q = r.copy(); q.loc[DAYS, S6[3:]] = r.loc[DAYS, S6[3:]].add(fxr[DAYS], axis=0); t[f"{h} R2 B {B}, in dollars (IDX money unhedged)"] = row(run(W, q, S6))
    p("before / after", pd.DataFrame(t).T)
    for B in (.088, .13, .17):
        W = weights("R2", B, S6, R); u = pd.DataFrame({"mean": W.mean(), "min": W.min(), "max": W.max(), "last": W.iloc[-1]}); p(f"R2 B {B} weights, units", u.round(3).T)
    # next month's weights: the same rule with data to 2026-11-27
    d = pd.Timestamp("2026-12-01", tz="UTC"); MS.append(d); import port; port.risk_state.__defaults__[0].clear(); st = risk_state(S6)[d]; MS.pop()
    x = erc(st[1]); p("sd a year % and weights set for December 2026", pd.DataFrame({"sd": st[0] * 365 ** .5 * 100} | {f"B {B}": limits(dict(zip(S6, x * B / 365 ** .5 / st[0])), S6) for B in (.088, .13, .17)}, index=S6).round(3)); port.risk_state.__defaults__[0].clear()
    W = weights("R2", .2, S6, R); e = W * RK.loc[DAYS, S6]; k = e.sum(axis=1) * 100; g = (W * G.loc[DAYS, S6]); m = W.flow * MAJ[DAYS]; al = g[S6[:3]].sum(axis=1) - m
    p("B 20%: how often a limit binds", str({"open risk mean %": k.mean().round(2), "p95": k.quantile(.95).round(2), "share of days >5%": (k > 5).mean().round(3), "alts gross mean": al.mean().round(2), "days >15%": (al > .15).mean().round(3), "majors mean": m.mean().round(3), "idx gross mean": g[S6[3:]].sum(axis=1).mean().round(2), "days idx>60%": (g[S6[3:]].sum(axis=1) > .6).mean().round(3)}) + "\n" + (e.mean() * 100).round(2).to_string())
def after():
    """The plan (R2 at B 0.088, two accounts, no transfers) against today, today sized to the same drawdown, and the best sleeve."""
    A_ = .33; merge = lambda ps: (lambda e: e.pct_change().fillna(e.iloc[0] - 1))(sum(a * (1 + x).cumprod() for a, x in ps))
    def today(r, k=1., w=(1 / 3, 1 / 3, 1 / 3)):
        lk = np.minimum(1, .05 / (4 * RK.loc[DAYS, "listing"]).clip(lower=1e-9)).shift(1).fillna(1); q = r.loc[DAYS]
        return merge([(w[0], k * 4 * lk * q.listing), (w[1], k * q.flow), (w[2], k * .3 * (q.v10 + q.altv4))])
    def plan(r, B=.088, names=S6, cost=1., a=A_):
        W = weights("R2", B, S6, R); W[[n for n in S6 if n not in names]] = 0.; wi = W[S6[3:]] / a; wi = wi.div(wi.sum(axis=1).clip(lower=1), axis=0); wc = W[S6[:3]] / (1 - a)
        if "gapA" in names: wc["gapA"] = (1 - .5 * wc.flow - .1 * wc.listing).clip(0, 1)
        return merge([(a, run(wi, r, S6[3:], cost=cost)), (1 - a, run(wc, r, S6[:3], cost=cost))])
    t, yrs, pr = {}, {}, {}
    for h in ("H0", "H50", "H50+"):
        r = cut(S6, h); x = plan(r); d95 = float(np.percentile(boot(x)["dd"], 95)); t[f"{h} plan"] = row(x)
        t[f"{h} plan, no gapA"] = row(plan(r, names=[n for n in S6 if n != "gapA"])); t[f"{h} plan, IDX share 0.5"] = row(plan(r, a=.5))
        t[f"{h} today"] = row(today(r)); k, _ = solve(lambda k: today(r, k), 1.5, d95); y = today(r, k); t[f"{h} today sized x{k:.2f} to the plan's dd95"] = row(y)
        t[f"{h} today by dollars (IDX $5.4k, crypto 2 x $100k)"] = row(today(r, 1., (.487, .487, .026)))
        b = boot(x)["yr"]; pr[h] = {"over today at the same dd95": round(100 * (b > boot(y)["yr"]).mean(), 1)}
        for n in ("flow", "gapA", "v10"): k, _ = solve(lambda k: single(n, k, h), UMAX[n], d95); z = single(n, k, h); pr[h][f"over {n} x{k:.2f} ({stat(z)['yr']:.1f}%/yr)"] = round(100 * (b > boot(z)["yr"]).mean(), 1)
        if h != "H50": yrs[f"{h} plan"], yrs[f"{h} today"] = (((1 + q).groupby(q.index.year).prod() - 1) * 100 for q in (x, today(r)))
    t["H0 plan, 2x costs"] = row(plan(R2X, cost=2.)); x = plan(R); t["H0 plan 2024-26 only"] = {k: round(v, 2) for k, v in stat(x["2024":]).items()}; t["H0 today 2024-26 only"] = {k: round(v, 2) for k, v in stat(today(R)["2024":]).items()}; t["H0 plan without best 10 days"] = {k: round(v, 2) for k, v in stat(x.drop(x.nlargest(10).index)).items()}
    x.round(7).to_csv(H / "plan_daily.csv"); p("plan against today", pd.DataFrame(t).T); p("by year %", pd.DataFrame(yrs).T.round(1)); p("share of paired paths where the plan earns more, %", str(pr)); mo = x.resample("ME").sum(); p("plan: worst months %", str((mo.nsmallest(4) * 100).round(1).to_dict()) + f" red months {(mo < 0).sum()} of {len(mo)}")
    p("leave one out at B 0.088 (one pot)", pd.DataFrame({f"{h} no {n}": row(book("R2", .088, [k for k in S6 if k != n], h)) for h in ("H0", "H50+") for n in S6}).T)
def check():
    """Weights must not move when later data is changed."""
    import port; W = weights("R2", .2, S6, R); W3 = weights("R3", .2, S6, R); bad = 0
    keep = port.RAW.copy()
    for d in (MS[10], MS[35], MS[60]):
        port.RAW.loc[d:] = port.RAW.loc[d:] * -3 + .01; port.risk_state.__defaults__[0].clear(); r2 = port.RAW.fillna(0)
        bad += not np.allclose(weights("R2", .2, S6, r2).loc[:d], W.loc[:d]); bad += not np.allclose(weights("R3", .2, S6, r2).loc[:d], W3.loc[:d]); port.RAW.loc[:] = keep
    port.risk_state.__defaults__[0].clear(); C = np.array([[1, .5, 0], [.5, 1, 0], [0, 0, 1]]); x = erc(C); rc = x * (C @ x); assert np.allclose(rc, rc[0], rtol=1e-3)
    U = W * 0; U["flow"] = 1.; z = run(U, R2X * 0 + .01, ["flow"] + S6[1:]); assert abs(z.iloc[5] - .01) < 1e-12
    assert bad == 0; p("checks", "weights unchanged by later data (6 of 6), equal risk contributions solved, one-sleeve book equals the sleeve")
{"base": base, "loo": loo, "size": size, "caps": caps, "kelly": kelly, "final": final, "check": check, "after": after}[sys.argv[1]]()
print(f"done {sys.argv[1]}")
