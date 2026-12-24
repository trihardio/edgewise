"""The three accounts, in full: results at both costs, days of the week, red runs, December, attacks, what to expect, and the daily returns to file."""
from accounts import *
B = "2026-11-30"; T0, WK, YR, chk, L = {}, {}, {}, [], {}
F = pd.read_parquet(H / "data/F.parquet"); f5 = lambda q: q.rolling(5).sum().iloc[4::5]; tab = lambda d, r=1: pd.DataFrame(d).T.map(lambda q: round(float(q), r) if isinstance(q, (float, np.floating)) else q).to_string()
def short(nm, x, s): T0[nm] = {k: s[k] for k in ("yr", "exbest", "sr", "vol", "dd", "day", "wkday", "wkend", "bills", "week", "month", "wd", "ww", "wm", "rd", "rw", "rm", "under")}
for nm in ACC:
    S, g = account(nm); x2, x1 = run(R2, S, g), run(R1, S, g); v = x2[:B]
    for c, x in (("2x", x2), ("1x", x1)): short(f"{nm} {c}", x, green(x, True)); x[:B].rename_axis("date").rename("ret").to_csv(H / (f"returns_{nm}.csv" if c == "1x" else f"data/returns_{nm}_2x.csv"), float_format="%.8f")
    WK[nm] = {d: f"{100*(v[v.index.day_of_week==i]>0).mean():.0f}% {1e4*v[v.index.day_of_week==i].mean():+.1f}bp" for i, d in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"))}
    for c, z in (("2x", v), ("1x", x1[:B])): YR[f"{nm} {c}"] = {y: f"{100*((1+q).prod()-1):+.0f}% {100*(q>0).mean():.0f}/{100*((1+q).resample('W').prod()>1).mean():.0f}/{100*((1+q).resample('ME').prod()>1).mean():.0f}" for y, q in z.groupby(z.index.year)}
    w = S.loc["2027-01-01"]; w = w[w * money(w.index, g) > .002]; m = w * money(w.index, g); s = shape(w, g); s["crash"] = float(s["crash"]); print(f"\n{nm}, January 2027, % of money:", ", ".join(f"{n} {100*q:.1f}" for n, q in m.sort_values(ascending=False).items()), "|", {k: round(float(q), 2) for k, q in s.items()})
    for case in ("tested", "plan", "half"): L[f"{nm}, {case}"] = lives(w, g, case)
    d0 = S.loc["2026-12-01"]; d = R1.loc["2026-12-01":"2026-12-20"]; al = [n for n in S if d0[n] > 0 and d[n].notna().all() and (d[n] != 0).any() and n not in ("shared", "flow1", "flow2", "listing1", "listing2")]; dx = d[al] @ d0[al]; mm = d0 * money(S.columns, g)
    k = v.index; A = np.column_stack([np.ones(len(f5(v))), f5(F.btc.loc[k]), f5(F.spy.loc[k])]); be = np.linalg.lstsq(A, f5(v), rcond=None)[0]; mo, wk = (1 + v).resample("ME").prod() - 1, (1 + v).resample("W").prod() - 1
    o = dict(account=nm, december_1x=100 * float(dx.sum()), dec_green=f"{(dx>0).sum()} of {len(dx)} days", dec_books=f"{100*mm[al].sum()/mm.sum():.0f}% of the money", autocorr=v.autocorr(1), var_ratio21=v.rolling(21).sum().var() / (21 * v.var()), sharpe_from_months=mo.mean() / mo.std() * 12 ** .5, skew=v.skew(), no_best20days=100 * ((1 + v.drop(v.nlargest(20).index)).prod() ** (365 / len(v)) - 1), beta_btc=be[1], beta_spy=be[2],
        green_day_bp=1e4 * v[v > 0].mean(), red_day_bp=1e4 * v[v < 0].mean(), green_week=100 * wk[wk > 0].mean(), red_week=100 * wk[wk < 0].mean(), green_month=100 * mo[mo > 0].mean(), red_month=100 * mo[mo < 0].mean(), t_months=mo.mean() / mo.std() * len(mo) ** .5)
    for tag, sh in (("IDX a day earlier, US later", {"id": -1, "us": 1}), ("IDX later, US earlier", {"id": 1, "us": -1}), ("crypto a day later", {"cr": 1})):
        Z = R2.copy()
        for p, q in sh.items(): cs = [n for n in Z if PL[n] == p]; Z[cs] = Z[cs].shift(q)
        gg = green(run(Z, S, g)); o[tag] = f"{gg['yr']:.1f}% {gg['day']:.0f}/{gg['week']:.0f}/{gg['month']:.0f}"
    for drop in ("flow", "fasth"):                                       # without a whole family of books, its money left idle
        Z = R2.copy(); cs = [n for n in Z if n.startswith(drop) or (drop == "flow" and n == "shared") or (drop == "fasth" and n in ("fast", "filing"))]; Z[cs] = 0; gg = green(run(Z, S, g)); o[f"without {drop}"] = f"{gg['yr']:.1f}% {gg['day']:.0f}/{gg['week']:.0f}/{gg['month']:.0f}"
    Z = R2.copy(); cs = [n for n in Z if PL[n] == "us"]; Z[cs] = Z[cs].sub(tb.reindex(Z.index), axis=0); gg = green(run(Z, S, g)); o["US books without any bill interest"] = f"{gg['yr']:.1f}% {gg['day']:.1f}/{gg['week']:.1f}/{gg['month']:.1f}"
    # a weekly short of the bitcoin still in it, slope from the last 250 days of the account as held
    b = (f_ := v.rolling(5).sum()).rolling(250).cov(F.btc.loc[k].rolling(5).sum()) / F.btc.loc[k].rolling(5).sum().rolling(250).var(); b = b.shift(1).clip(-.5, .5).fillna(0).groupby(np.arange(len(k)) // 7).transform("first"); z = v - b * F.btc.loc[k] - b.diff().abs().fillna(0) * .0007; gg = green(z); dm = (z / z.std() - v / v.std()).resample("ME").sum(); o["short leftover bitcoin"] = f"{gg['yr']:.1f}% {gg['day']:.0f}/{gg['week']:.0f}/{gg['month']:.0f}, t {dm.mean()/dm.std()*len(dm)**.5:.1f}"; chk.append(o)
    saved = raw(ACC[nm][0]); rng = np.random.default_rng(0)
    for dd in ("2022-01-01", "2024-06-01", "2026-03-01"):                        # everything from that day on turned into noise: the decision of that day may not change
        t = pd.Timestamp(dd); N = R2.copy(); N.loc[t:] = rng.normal(0, .03, N.loc[t:].shape); a = one(N, t, *ACC[nm][2:], pools=("hedged",), hows=("erc",), bad=CARRY); assert all(np.allclose(pd.Series(q).sort_index(), pd.Series(saved[t][key]).sort_index()) for key, q in a.items() if q), (nm, dd)
P21 = H.parents[1] / "round21/portfolio"
for a in ("steady", "aggressive", "moonshot"): d = pd.read_csv(P21 / f"returns_{a}_rolling_menu.csv", parse_dates=[0], index_col=0).iloc[:, 0]; d.index = pd.DatetimeIndex(d.index).as_unit("ns"); short(f"r21 {a}, picked each Jan 1x", d, green(d["2022":], True))
pd.DataFrame(T0).T.to_csv(H / "data/final.csv"); pd.DataFrame(L).T.to_csv(H / "data/final_expect.csv")
print("\n" + tab(T0)); print("\n" + pd.DataFrame(WK).T.to_string()); print("\n" + pd.DataFrame(YR).T.to_string()); print("\n" + pd.DataFrame(chk).set_index("account").T.map(lambda q: round(q, 3) if isinstance(q, float) else q).to_string()); print("\n" + pd.DataFrame(L).T.to_string()); print("noise test passed")
