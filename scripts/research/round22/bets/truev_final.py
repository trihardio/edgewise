"""TruEV Early Bird over the market's whole life (17 April to 23 December 2026) in one simulator, with the real settling hours. Account of 1,000 dollars, 25 contracts a bet at most. truev_final.py"""
from truev_old import *
v = pd.concat([vo, vn]).sort_index(); f = honest(v)
def filled(q):
    """A quote stands until the next one: hourly candles are only printed when something happened."""
    R = []
    for t, g in q.groupby("t"):
        g = g.drop_duplicates("k").set_index("k"); a = g[["bid", "ask", "d", "f", "yes"]].reindex(range(int(g.index.min()), 25)); a[["bid", "ask", "d", "f", "yes"]] = a[["bid", "ask", "d", "f", "yes"]].ffill(); a["bid1"], a["ask1"] = a.bid.shift(-1), a.ask.shift(-1); a["t"] = t; R.append(a.reset_index(names="k"))
    a = pd.concat(R, ignore_index=True); a["tau"], a["c"] = a.k, a.d; return a
qn = quotes_(x); L = pd.read_parquet(D / "data/list_KXTRUEV.parquet").drop_duplicates("t"); L["d"] = pd.to_datetime(L.event.str.split("-").str[1], format="%y%b%d"); n = L[L.d == "2026-12-23"].rename(columns={"strike": "f"}); n["yes"] = (n.result == "yes") * 1.; m = pd.read_parquet(D / "data/truev_min.parquet"); m = m[m.t.isin(n.t)].sort_values(["t", "ts"]); m["k"] = np.ceil((pd.to_datetime(m.ts, unit="s") - pd.Timestamp("2026-12-23")).dt.total_seconds() / 3600).astype(int); m = m.drop_duplicates(["t", "k"], keep="last").merge(n[["t", "d", "f", "yes"]], on="t")
cols = ["t", "k", "bid", "ask", "d", "f", "yes"]; q = filled(pd.concat([panel()[cols], qn[cols], m[cols]], ignore_index=True)); j = chance(q, f); J = j[j.k.between(1, 23)].copy(); mo = lambda b: b.assign(mo=b.d.dt.month)
print("days", J.d.nunique(), J.d.min().date(), J.d.max().date(), "markets", J.t.nunique()); two = (J.bid > 0) & (J.ask < 1); J["lm"], J["lp"], J["X"] = lg(J.mid), lg(J.P), np.nan; ds = sorted(J.d.unique())
for i in range(10, len(ds)): tr = J[two & (J.d < ds[i - 1])]; te = J.index[two & (J.d == ds[i])]; u = logit.fit(tr[["lm", "lp"]], tr.yes, 5.); J.loc[te, "X"] = logit.prob(u, J.loc[te, ["lm", "lp"]])
Y = J.dropna(subset=["X"]); print("blend weights at the end", np.round(u, 2), "| log loss middle", loss(Y.mid, Y.yes).mean().round(3), "copper", loss(Y.P, Y.yes).mean().round(3), "blend", loss(Y.X, Y.yes).mean().round(3))
V = {}
for nme, z, p in (("copper", J, "P"), ("blend", Y, "X")):
    for ed in (.03, .05, .1): V[nme, ed] = bets(z, ed, p=p); line(f"{nme} edge {ed}", mo(V[nme, ed]), "mo"); line("   an hour later", mo(bets(z, ed, p=p, late=True)), "mo"); line("   3c worse", mo(bets(z, ed, slip=.03, p=p)), "mo")
al = pd.bdate_range("2026-04-17", "2026-12-23"); B = 1000.
def acct(b, lab, cap=25, a0=None):
    d = (np.minimum(50 / b.cost, cap) * b.pl).groupby(b.d).sum().reindex(al).fillna(0.); d = d[d.index >= (a0 or al[0])]; r = d / B; c = r.cumsum(); dd = (c - c.cummax().clip(lower=0)).min(); w = d.resample("W").sum(); mm = d.resample("ME").sum()
    print(f"{lab:36s} $ {d.sum():+.0f} on {B:.0f} in {len(d)} days, simple pace {100 * r.mean() * 252:+.0f}% a year, Sharpe {r.mean() / r.std() * 252 ** .5:.1f}, worst fall {-100 * dd:.1f}%, green days {100 * (d > 0).mean():.0f}% (of {int((d != 0).sum())} days with a result {100 * (d[d != 0] > 0).mean():.0f}%), weeks {100 * (w > 0).mean():.0f}%, months {100 * (mm > 0).mean():.0f}%, worst day {100 * r.min():.1f}%, staked a day $ {(np.minimum(50 / b.cost, cap) * b.cost).sum() / len(d):.0f}, avg win/loss c {100 * b.pl[b.pl > 0].mean():.0f}/{100 * b.pl[b.pl <= 0].mean():.0f} | months", mm.round(0).astype(int).tolist()); return r
r0 = acct(V["copper", .05], "copper 5c (frozen rule)"); r1 = acct(V["blend", .05], "blend 5c"); acct(bets(J, .05, p="P", late=True), "copper 5c, an hour later"); acct(bets(Y, .05, p="X", late=True), "blend 5c, an hour later"); acct(bets(J, .05, slip=.03, p="P"), "copper 5c, 3c worse"); b2 = V["copper", .05].copy(); b2["pl"] -= fee(b2.cost); acct(b2, "copper 5c, fee twice"); acct(V["copper", .05], "copper 5c, 5 contracts at most", 5)
# rolling choice: every month the setting that earned most in all earlier months
ch, pick_ = [], []
for a in pd.period_range("2026-06", "2026-12", freq="M"): past = {k: (np.minimum(50 / b.cost, 25) * b.pl)[b.d < a.start_time - pd.Timedelta(days=1)].sum() for k, b in V.items()}; k = max(past, key=past.get); b = V[k]; ch.append(b[b.d.dt.to_period("M") == a]); pick_.append(f"{a}:{k[0]} {k[1]}")
R = pd.concat(ch); print("rolling choice", pick_); line("rolling choice, June to December", mo(R), "mo"); r2 = acct(R, "rolling choice", a0=pd.Timestamp("2026-06-01")); print("without its best month", {n: round(100 * (r.sum() - r.resample("ME").sum().max()), 1) for n, r in (("frozen", r0), ("blend", r1), ("rolling", r2))})
for n, r in (("truev_early_bird", r0), ("truev_blend", r1), ("truev_rolling", r2)): r.rename_axis("date").rename("ret").to_csv(D / f"returns_{n}.csv")
V["copper", .05][["d", "t", "f", "side", "k", "cost", "P", "yes", "pl"]].to_csv(D / "truev_betlist.csv", index=False)
