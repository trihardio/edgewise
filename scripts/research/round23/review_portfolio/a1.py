"""1. Rebuild: weights, tested accounts, old and new; series against the reviewers' own files; do the dates line up; does any weight see the future."""
import json; from own23 import *
R = panel(); J = json.load(open(PF / "accounts.json"))
rv = lambda f: csv(R23 / f); u = O.fx().pct_change(); usd = lambda s: (1 + s) * (1 + u.reindex(s.index).fillna(0)) - 1
for n, f in dict(desk="review_us_desk/returns_us_desk_without_engine_compounding.csv", v_new="review_costs_stocks/returns_rebuilt_vote_edge.csv", t_new="review_costs_stocks/returns_rebuilt_neural_averaged.csv").items(): s = rv(f); s = usd(s) if n[0] in "vt" else s; d = (s - R[n]).dropna(); print(n, "against its reviewer's file: biggest day gap", f"{d.abs().max():.6f}", "days", len(d))
print("\nyear by year, old file of round 22 against this round's old form (same rule)"); yr = lambda s: ((1 + s.dropna()).groupby(s.dropna().index.year).prod() - 1).mul(100).round(0).astype(int).to_dict()
for a, b in (("flowc", "f_old"), ("lean_two", "l_old"), ("vote_new1", "v_old"), ("three_new", "t_old"), ("fresh_d", "fd_old")): q = R.loc["2022":END, [a, b]]; j = q.dropna(); print(a, yr(q[a]), "|", b, yr(q[b]), "| corr at -1, 0, +1 days", [round(float(j[a].corr(j[b].shift(k))), 2) for k in (-1, 0, 1)])
for a, b in (("f_old", "f_net"), ("l_old", "l_net"), ("f_net", "f_chain"), ("v_old", "v_new"), ("t_old", "t_new"), ("fd_old", "desk_new"), ("desk", "desk_new")): print(b, yr(R.loc["2022":END, b]), "vs", a, yr(R.loc["2022":END, a]), "corr", round(float(R[a].corr(R[b])), 2))
R2 = panel(True); out = {}
for a in ACC:
    lab = csv(PF / f"returns_{a}.csv"); D, cut = add_day(R, NEW, a); D2, _ = add_day(R2, NEW, a, True, wd=R); w, m = wts(NEW, 1., KEEP[a])(D, 2027, NEW, *ACC[a]); g = max(abs(w[k] - v) for k, v in J[a]["units"].items())
    x = chain(D, NEW, a, 1., KEEP[a]); x2 = chain(D2, NEW, a, 1., KEEP[a]); b = chain(R, OLD, a); r22 = chain(R, O.SIX, a); xm = chain(D, NEW, a, 1., KEEP[a], reset="M")
    print(f"\n== {a}: biggest weight gap to accounts.json {g:.4f}, day half cut on {cut[0]}% of weekdays, mean {cut[1]}; daily gap to the lab's file {(x-lab).abs().max():.5f}\n  lab ", stats(lab), "\n  mine", stats(x), "\n  2x  ", stats(x2), "\n  paid monthly", stats(xm)["yr"], "\n  six as they run", stats(b), "\n  round 22", stats(r22))
    P = R.copy(); bad = 0.
    for y in range(2022, 2027): Z = D.copy(); Z.loc[f"{y}-01-01":] = np.random.default_rng(y).normal(0, .05, Z.loc[f"{y}-01-01":].shape); bad = max(bad, float((BASEW(D, y, NEW, *ACC[a])[0] - BASEW(Z, y, NEW, *ACC[a])[0]).abs().max()))
    print("  weights moved by random future data:", bad); print("  green", {k: v for k, v in green(x).items() if k[:4] in ("day", "week", "mont") or k[:3] == "run"}); out[a] = pd.DataFrame(dict(new=x, new2=x2, old=b, r22=r22))
pd.concat(out).to_parquet(ME / "tested.parquet")
