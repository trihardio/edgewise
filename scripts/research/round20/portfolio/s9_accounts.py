"""Step 8: the three accounts. Units, money, chain, honest chain, forward paths, attacks. Writes accounts.json and returns_<account>.csv."""
from mix import *
import json
from s7_pick import pick, pool
R, D = pd.read_parquet(H / "data/R.parquet"), pd.read_parquet(H / "data/D.parquet"); T = plan_table(R); R2 = load(2); usdidr = 1 / fx().iloc[-1]; print("rupiah per dollar", round(usdidr), "| Taiwan dollars", round(1 / twd().iloc[-1], 1))
TWO = ["flow2", "lean", "vote", "nthree", "engineA", "filing"]; HOTV = ["flow2", "lean", "vote", "nthree", "engineA"]
ACC = dict(steady=(TWO, dict(cr=.35, id=.35, us=.4), 1.), aggressive=(TWO, dict(cr=.5, id=.4, us=.4), 2.), moonshot=(HOTV, dict(cr=.5, id=.4, us=.4), 2.25)); out = {}
short = lambda s, *k: {a: float(s[a]) if a != "years" else s[a] for a in (k or s)}
for a, (menu, cap, fc) in ACC.items():
    w, m = alloc(R, 2027, menu, cap, fc); x = chain(R, menu, cap, fc); x.rename("ret").rename_axis("date").to_csv(H / f"returns_{a}.csv", float_format="%.8f"); s = summ(x); print(f"\n== {a}: money", (100 * m).round(1).to_dict(), "units %", (100 * w).round(1).to_dict(), "| total", round(w.sum(), 2), "notional per crypto dollar", round(notional(w, m), 2)); print("chain", short(s), "vol", round(100 * x.std() * 365 ** .5, 1))
    for y in (2022, 2024, 2026): Z = R.copy(); Z.loc[f"{y}-01-01":] = 9.; assert np.allclose(alloc(R, y, menu, cap, fc)[0], alloc(Z, y, menu, cap, fc)[0])
    rp = (1 + x) * (1 + (1 / fx()).pct_change().reindex(x.index).fillna(0)) - 1; print("in rupiah", short(summ(rp), "yr", "sr", "dd"), "| 2x costs", short(summ(chain(R2, menu, cap, fc)), "yr", "sr", "dd"))
    M = {y: pick(R, y, 2, pool) for y in range(2022, 2027)}; r = chain(R, M, cap, fc); print("books picked each January too:", short(summ(r)), "| 2x costs", float(summ(chain(R2, M, cap, fc))["yr"]))
    F = {c: forward(D, T, w, m, case=c, N=8000) for c in ("tested", "plan", "half")}; [print("  ", c, {k: float(v) for k, v in f.items()}) for c, f in F.items()]
    print("   plan, other seeds:", [(f["yr"], f["dd_bad"], f["half"]) for f in (forward(D, T, w, m, seed=k, N=8000) for k in (1, 2))], "| crash day every 5 years", {k: v for k, v in forward(D, T, w, m, crash=.2, N=8000).items() if k in ("yr", "dd_bad", "half")}, "| never", {k: v for k, v in forward(D, T, w, m, crash=0, N=8000).items() if k in ("yr", "dd_bad", "half")}, "| exchange fails 3% a year", {k: v for k, v in forward(D, T, w, m, fail=.03, N=8000).items() if k in ("yr", "dd_bad", "half")})
    t = T.copy(); t.loc["flow2", "plan"] = 0; print("   Flow Book earns nothing: planned", {k: v for k, v in forward(D, t, w, m, N=8000).items() if k in ("yr", "dd_bad", "half")})
    print("   leave one out yr/sr/dd:", {n: tuple(float(summ(chain(R, [q for q in menu if q != n], cap, fc))[k]) for k in ("yr", "sr", "dd")) for n in menu})
    sh = R.copy(); i = [n for n in N if PL[n] == "id"]; u = [n for n in N if PL[n] == "us"]; sh[i] = sh[i].shift(-1); sh[u] = sh[u].shift(1); print("   IDX a day earlier, US a day later:", short(summ(chain(sh, menu, cap, fc)), "yr", "sr", "dd"))
    P = pd.DataFrame(pots(R[:END], w, m), R[:END].index); q = P["2022":]; k = ((1 + q).rolling(21).apply(np.prod, raw=True) - 1).min(); print("   worst 21 days by place", (100 * k).round(1).tolist(), "together", round(100 * float(k @ m.to_numpy()), 1), "| 20 Feb to 31 Mar 2020, IDX and US parts, points of the account:", (100 * ((1 + P["2020-02-20":"2020-03-31"]).prod() - 1) * m.to_numpy()).round(1).tolist()[1:], "| 10-13 Oct 2025 at the close", round(100 * float(((1 + P["2025-10-10":"2025-10-13"]).prod() - 1) @ m.to_numpy()), 1), "| worst-price crash", round(-100 * sum(w[n] * CRASH[n] for n in w.index if PL[n] == "cr"), 1))
    d = R.loc["2026-12-01":"2026-12-21", w.index].fillna(0); e = (1 + d).prod() - 1; e["flow2"] = -.0184; w6 = alloc(R, 2026, menu, cap, fc)[0]; print("   December 1-21, 2026:", round(100 * float((w6 * e[w6.index]).sum()), 1), (100 * e).round(1).to_dict())
    out[a] = dict(menu=menu, caps=cap, crypto_size=fc, money={p: round(float(v), 4) for p, v in m.items()}, units={n: round(float(v), 4) for n, v in w.items()}, tested=short(s), planned={k: float(v) for k, v in F["plan"].items()}, half_wrong={k: float(v) for k, v in F["half"].items()})
json.dump(out, open(H / "accounts.json", "w"), indent=1)
