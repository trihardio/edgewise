"""The daily list for the app, simple form: prices only. Three measures (r126, r126_21, rm126) each name the three strongest members and keep a name while it ranks 9th or better; one fifth of the money acts each weekday. -> data/picks.json, and what such picks have earned"""
import json
from book import *
from final import atleast
def simple(): return np.mean([target(rk(k), 3, 5, 9, "eq") for k in SETS["6m"]], 0)
def table(W, lo=.03):
    """every fifth evening from 2014: each name wanted at 3% or more, next 5, 21 and 63 sessions from the next close, against QQQ"""
    L = np.cumsum(np.log1p(R), 0); Q = np.cumsum(np.log1p(qqq)); rows = []
    for t in range(span(2014, 2014)[0], T - 6, 5):
        for k in np.flatnonzero(W[t] >= lo):
            r = {f"r{h}": np.exp(L[t + 1 + h, k] - L[t + 1, k]) - 1 if t + 1 + h < T else np.nan for h in (5, 21, 63)}; r |= {f"q{h}": np.exp(Q[t + 1 + h] - Q[t + 1]) - 1 if t + 1 + h < T else np.nan for h in (5, 21, 63)}; rows.append(dict(t=t, k=k, w=W[t, k], y=int(yr[t]), **r))
    return pd.DataFrame(rows)
def say(lab, x): print(f"{lab:26s} n {len(x):5d}  " + "  ".join(f"{h}d: up {100 * (x[f'r{h}'].dropna() > 0).mean():.0f}% avg {100 * x[f'r{h}'].mean():.1f}% (QQQ {100 * x[f'q{h}'].mean():.1f}) beat QQQ {100 * (x[f'r{h}'] > x[f'q{h}'])[x[f'r{h}'].notna()].mean():.0f}% when wrong {100 * x[f'r{h}'][x[f'r{h}'] <= 0].mean():.1f}%" for h in (5, 21, 63)), flush=True)
if __name__ == "__main__":
    line("QQQ", qqq); W = simple(); r, to, n = trade(W); line("simple form, all places", r, f"turnover {to:.1f} names {n:.1f}"); W2 = atleast(W, .03); r2, to, n = trade(W2); line("simple form, 3% and more", r2, f"turnover {to:.1f} names {n:.1f}"); print(years(r2, 2014)); line("  2014-19", r2, a=2014, b=2019); line("  2020-26", r2, a=2020)
    for s in (.25, .30, .35, .40): DDN[:] = 0; q, t3, _ = trade(W2, stop=s); line(f"  with a stop {100 * s:.0f}% under its best close", q)
    x = table(W2); say("all picks", x); say("20% of the account or more", x[x.w >= .2]); say("10 to 20%", x[(x.w >= .1) & (x.w < .2)]); say("3 to 10%", x[x.w < .1]); nm = pd.DataFrame([(t, k, 0., int(yr[t])) for t in range(span(2014, 2014)[0], T - 6, 25) for k in np.flatnonzero(M[t])], columns=["t", "k", "w", "y"]); L = np.cumsum(np.log1p(R), 0); Q = np.cumsum(np.log1p(qqq))
    for h in (5, 21, 63): e = np.minimum(nm.t + 1 + h, T - 1); ok = nm.t + 1 + h < T; nm[f"r{h}"] = np.where(ok, np.exp(L[e, nm.k] - L[nm.t + 1, nm.k]) - 1, np.nan); nm[f"q{h}"] = np.where(ok, np.exp(Q[e] - Q[nm.t + 1]) - 1, np.nan)
    say("any member", nm); g = x.groupby("y"); print("21 sessions over QQQ by year", {y: round(100 * (v.r21 - v.q21).mean(), 1) for y, v in g}); m = x.assign(b=x.t // 21).groupby("b").apply(lambda v: (v.r21 - v.q21).mean(), include_groups=False).dropna(); print(f"months {len(m)}, average {100 * m.mean():.1f}%, t {m.mean() / m.std() * len(m) ** .5:.1f}, share of months ahead {100 * (m > 0).mean():.0f}%")
    t = T - 1; P = pd.DataFrame(z["P"]).ffill().values; X = np.cumsum(np.log1p(R), 0); rank = {k: pd.DataFrame(np.where(M, F(k), np.nan)).rank(axis=1, ascending=False).values[t] for k in SETS["6m"]}; out = []
    for k in np.argsort(-W2[t]):
        if W2[t, k] <= 0: break
        since = np.flatnonzero(W2[:, k] == 0)[-1] + 1; hi = np.exp(X[max(since, t - 126):t + 1, k].max() - X[t, k]) * P[t, k]; why = f"up {100 * (np.exp(F('r126')[t, k]) - 1):.0f}% in six months (rank {int(rank['r126'][k])}), {100 * (np.exp(F('r126_21')[t, k]) - 1):.0f}% without the last month (rank {int(rank['r126_21'][k])}), {int(rank['rm126'][k])} of 100 once the market is taken out"
        out.append(dict(name=str(NAME[k]), weight=round(float(W2[t, k]), 3), price=round(float(P[t, k]), 2), since=str(days[since]), reason=why, sell_when="it ranks below 9th on all three measures at its weekday turn", disaster_stop=round(float(hi * .70), 2)))
    won = lambda v: dict(looks=len(v), next_21_sessions_avg_pct=round(100 * v.r21.mean(), 1), qqq_avg_pct=round(100 * v.q21.mean(), 1), up_pct=round(100 * float((v.r21.dropna() > 0).mean())), ahead_of_qqq_pct=round(100 * float((v.r21 > v.q21)[v.r21.notna()].mean())), avg_when_wrong_pct=round(100 * v.r21[v.r21 <= 0].mean(), 1))
    earned = {"since": "2014", "all": won(x), "20% or more": won(x[x.w >= .2]), "10 to 20%": won(x[(x.w >= .1) & (x.w < .2)]), "under 10%": won(x[x.w < .1]), "any member of the index": won(nm)}
    (D / "picks.json").write_text(json.dumps(dict(asof=str(days[t]), rule="Strongest Few, simple form", picks=out, such_picks_earned=earned), indent=1), encoding="utf-8")
    for o in out: print(o["name"], o["weight"], o["price"], "since", o["since"], "|", o["reason"], "| stop", o["disaster_stop"])
    pd.DataFrame({"date": days, "ret": r2})[yr >= 2014].to_csv(Path(__file__).parent / "returns_strongest_few_simple.csv", index=False); log("simple form", 5, "equal weights, 3% floor, 3 far stops", "see report")
