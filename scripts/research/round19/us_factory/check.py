"""Self-check: known prices, no look-ahead in the yearly fit, the simulator against a hand calculation, and what the lock-up rule holds next."""
from lockroll import *
import sim as S
j = {k: int(np.searchsorted(ciks, c)) for k, c in dict(AAPL="0000320193", META="0001326801", SIVB="0000719739").items()}
i0, i1 = np.searchsorted(days, np.datetime64("2012-05-18")), np.searchsorted(days, np.datetime64("2026-12-21")); assert abs(np.prod(1 + R[i0 + 1:i1 + 1, j["META"]].astype("f8")) / (722.49 / 38.23) - 1) < .03; assert days[LAST[j["SIVB"]]] == np.datetime64("2023-03-09") and END[j["SIVB"]] == 2
# one trade by hand: bought at the open, held 5 sessions, costs both ways
f = pd.read_parquet(D / "fe.parquet"); x = f[f.isopen & (f.x5 > 0) & (f.mc > 1e9) & (f.ent > 1000)].iloc[[0]]; s, tr, _ = S.sim(x, 5, 10, detail=True); r = x.iloc[0]; c = S.cost_side(x)[0]; RT = terminal(R); g = (1 - c) ** 2 / O[r.ent, r.j] * np.prod(1 + RT[r.ent + 1:r.x5 + 1, r.j].astype("f8")) - 1; assert abs(tr.ret[0] - g) < 1e-6 and abs(((1 + s).prod() - 1) - g / 10) < 1e-6
# the yearly fit must not move when later events are deleted
import ridge2 as Z
h = 5; y = np.asarray(Z.f.a5.clip(-.3, .5) - Z.cost); q, _ = Z.score(h, y); y2 = np.where(Z.f.x5 >= np.flatnonzero(yr == 2019)[0], 9.9, y); q2, _ = Z.score(h, y2); m = np.asarray(Z.f.y <= 2019) & np.isfinite(q); assert np.allclose(q[m], q2[m]); print("checks pass")
B = np.load(D / "lock_B.npy"); k = [i for i, v in enumerate(V) if v[2] in ("big", "all")]; print("chain without the gain filter (big/all only)", stats(chain(B[:, k])[0])); s, _ = chain(B); print("2022 to 2026 a year", stats(s["2022":]), "2014-19", stats(s["2014":"2019"]))
C2 = C[(C.e >= T)]; print("in the window now:", [(str(pd.Timestamp(c.d).date() + pd.Timedelta(days=180)), YS_[c.j], round(c.p, 1), round(c.mc / 1e9, 2), round(c.ret, 2)) for YS_ in [np.load(D / "meta.npz")["YS"]] for c in C2.itertuples()])
n = duckdb.sql(f"select cik, min(fd)::date d from '{D}/cat.parquet' where form='424B4' group by 1 having min(fd)>='2026-06-24'").df(); print("424B4 since 2026-06-24 in the panel:", len(n))
rows = [("ins_study_groups", 47), ("ins_fixed_rules", 24), ("ins_rule_grid", 576), ("ins_rule_grid_no_offering", 576), ("ins_chain_modes", 10), ("ridge_with_survivor_leak_discarded", 18), ("ridge_first", 18), ("ridge_scorecard", 12), ("ridge_net_of_spread", 48), ("edgar_form_types_first_index", 145), ("edgar_form_types", 128), ("diluter_short_book", 54), ("context_spinoff_ipo_momentum_reversal_timing", 40), ("lockup_path_cuts", 15), ("lockup_grid_10pct", 90), ("lockup_grid_25pct", 90)]
t = pd.DataFrame(rows, columns=["family", "versions"]); G = pd.read_csv(D / "lock_info.csv"); pd.concat([t, G.assign(family="lockup:" + G.back.astype(str) + "/" + G.out.astype(str) + "/" + G.flt + "/" + G.dv.astype(int).astype(str), versions=0)[["family", "versions", "n", "tr", "win", "cagr", "sh", "dd"]]]).to_csv(D.parent / "trials.csv", index=False); print("versions", t.versions.sum())
