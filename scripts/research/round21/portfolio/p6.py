"""Step 6: the three accounts. Weights, tested chain, rolling proof, planned paths, attacks. Writes accounts.json and returns_<account>.csv."""
from mix21 import *
from s7_pick import pick, pool
R, R2, D = (pd.read_parquet(P / f"data/{k}.parquet") for k in ("R", "R2", "D")); T = plan(R); usdidr = 1 / M.fx().iloc[-1]; f1 = lambda d, *k: {a: (float(d[a]) if a != "years" else d[a]) for a in (k or d)}
F6 = ["flowv", "leanv", "vote", "nthree", "engineA", "fasth"]; ACC = dict(steady=(F6, C35, 1., 1.), aggressive=(F6, C40, 2., 1.), moonshot=(F6, C40, 2.25, 1.5)); OLDACC = dict(steady=(R20A, C35, 1.), aggressive=(R20A, C40, 2.), moonshot=(R20M, C40, 2.25)); out = {}; rng = np.random.default_rng(21)
OLDP, NEWP = [n for n in pool if not n.startswith("tw")], [n for n in pool + list(NEW21) if not n.startswith("tw") and n not in ("grain", "farm")]
kk = ("yr", "lo", "hi", "dd", "dd_bad", "wm", "wm_bad", "half", "down", "crash_day"); sh = ("yr", "dd_bad", "half"); print("rupiah per dollar", round(usdidr))
def boot(d, n=4000, L=42):
    x = d.to_numpy(); k = int(np.ceil(len(x) / L)); s = rng.integers(0, len(x), (n, k)); return x[(s[:, :, None] + np.arange(L)).reshape(n, -1)[:, :len(x)] % len(x)].mean(1) * 36500
for a, (mn, cap, fc, fu) in ACC.items():
    w, m = alloc(R, 2027, mn, cap, fc, fu); x = chain(R, mn, cap, fc, fu); s = summ(x); x.rename("ret").rename_axis("date").to_csv(P / f"returns_{a}.csv", float_format="%.8f")
    print(f"\n== {a}: money", (100 * m).round(1).to_dict(), "| units %", (100 * w).round(1).to_dict(), "| total", round(w.sum(), 2), "| peak crypto positions per crypto dollar", round(notional(w, m), 2), "| smallest account $", round(1e8 / usdidr / w["vote"], -2)); print("tested", f1(s))
    for y in (2022, 2024, 2026): Z = R.copy(); Z.loc[f"{y}-01-01":] = 9.; assert np.allclose(alloc(R, y, mn, cap, fc, fu)[0], alloc(Z, y, mn, cap, fc, fu)[0])          # January weights do not see later data
    rp = (1 + x) * (1 + (1 / M.fx()).pct_change().reindex(x.index).fillna(0)) - 1; print("in rupiah", f1(summ(rp), "yr", "sr", "dd"), "| 2x costs", f1(summ(chain(R2, mn, cap, fc, fu)), "yr", "sr", "dd", "exbest"))
    o = chain(R, *OLDACC[a]); g = np.log1p(x) - np.log1p(o); e = np.log1p(x * o.std() / x.std()) - np.log1p(o); b1, b2 = boot(g), boot(e); print(f"against round 20's {a}: {summ(o)['yr']:.1f}% a year; gain {g.mean()*36500:+.1f} log points a year (5-95% {np.percentile(b1,5):+.1f} to {np.percentile(b1,95):+.1f}), at equal swings {e.mean()*36500:+.1f} ({np.percentile(b2,5):+.1f} to {np.percentile(b2,95):+.1f})")
    for nm, q in (("old pool", OLDP), ("old+new pool", NEWP)): menu = {y: pick(R, y, 2, q) for y in range(2022, 2027)}; r = chain(R, menu, cap, fc, fu); print("books picked each January,", nm, f1(summ(r)), "| 2x", float(summ(chain(R2, menu, cap, fc, fu))["yr"]))
    if nm: r.rename("ret").rename_axis("date").to_csv(P / f"returns_{a}_rolling_menu.csv", float_format="%.8f")
    F = {c: forward(D, T, w, m, fu, c) for c in ("tested", "plan", "half")}; [print("  ", c, f1(v, *kk)) for c, v in F.items()]; Z = lambda t=T, d=D, **k: f1(forward(d, t, w, m, fu, **k), *sh)
    print("   seeds", [Z(seed=k) for k in (1, 2)]); print("   crash every 5 years", Z(crash=.2), "| every crash hits stocks too", Z(joint=1.), "| exchange fails 3% a year", Z(fail=.03))
    t = T.copy(); t.loc["flowv", "plan"] = 0; print("   Flow Book earns nothing", Z(t)); t = T.copy(); t.loc["fasth", "plan"] = CASH; print("   Filing Drift earns cash only", Z(t))
    d = D.copy(); d["fasth"] = D["fast"]; t = T.copy(); t.loc["fasth"] = T.loc["fast"]; print("   hedge does nothing (plain book in its place)", Z(t, d), "tested", f1(summ(chain(R.assign(fasth=R["fast"]), mn, cap, fc, fu)), "yr", "sr", "dd"))
    print("   leave one out", {n: tuple(float(summ(chain(R, [q for q in mn if q != n], cap, fc, fu))[k]) for k in ("yr", "sr", "dd")) for n in mn})
    c = R.copy(); i, u = [[n for n in R if PL[n] == p] for p in ("id", "us")]; c[i] = c[i].shift(-1); c[u] = c[u].shift(1); print("   IDX a day earlier, US a day later", f1(summ(chain(c, mn, cap, fc, fu)), "yr", "sr", "dd"))
    q = pd.DataFrame(pots(R[:END], w, m, fu), R[:END].index); print("   20 Feb to 31 Mar 2020, points of the account, IDX and US", (100 * ((1 + q["2020-02-20":"2020-03-31"]).prod() - 1) * m.to_numpy()).round(1).tolist()[1:], "| worst-price crypto day", round(-100 * sum(w[n] * CRASH[n] for n in w.index if PL[n] == "cr"), 1), "| one exchange gone", round(-50 * m["cr"], 1), "| rupiah -20%", round(-20 * m["id"], 1))
    w6 = alloc(R, 2026, mn, cap, fc, fu)[0]; dec = (1 + R.loc["2026-12-01":"2026-12-21", w6.index].fillna(0)).prod() - 1; print("   December 1-21, 2026", round(100 * float((w6 * dec).sum()), 1), (100 * dec).round(1).to_dict())
    H = {p: [n for n in NEWP if PL[n] == p] for p in PLACES}; rs = [summ(chain(R, [str(z) for p in PLACES for z in rng.choice(H[p], 2, replace=False)], cap, fc, fu)) for _ in range(150)]; print(f"   150 random menus of the same shape: median {np.median([z['yr'] for z in rs]):.0f}% a year, Sharpe {np.median([z['sr'] for z in rs]):.2f}; beaten on return {100*np.mean([z['yr'] < s['yr'] for z in rs]):.0f}%, on Sharpe {100*np.mean([z['sr'] < s['sr'] for z in rs]):.0f}%", flush=True)
    out[a] = dict(menu=mn, caps=cap, crypto_size=fc, us_size=fu, money={p: round(float(v), 4) for p, v in m.items()}, units={n: round(float(v), 4) for n, v in w.items()}, tested=f1(s), planned=f1(F["plan"], *kk), half_wrong=f1(F["half"], *kk))
json.dump(out, open(P / "accounts.json", "w"), indent=1)
