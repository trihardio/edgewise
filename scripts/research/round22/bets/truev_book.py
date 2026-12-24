"""TruEV Early Bird as an account: frozen rule, 5 August to 23 December 2026, real quotes, real fees, sizes limited by what takers really bought. Luck checks, blend with the quote, returns file. truev_book.py"""
from truev3 import *
x = markets(); v = index(x); q = quotes_(x)
# 23 December from the minute panel's list (settled 1028.85); hourly quotes from its one-minute quotes
L = pd.read_parquet(D / "data/list_KXTRUEV.parquet").drop_duplicates("t"); L["d"] = pd.to_datetime(L.event.str.split("-").str[1], format="%y%b%d"); new = L[L.d == "2026-12-23"]; v[pd.Timestamp("2026-12-23")] = np.log(1028.85); v = v.sort_index()
m = pd.read_parquet(D / "data/truev_min.parquet"); m = m[m.t.isin(new.t)]; grid_ = pd.date_range("2026-12-23 02:00", "2026-12-24 04:00", freq="h"); N = []
for t, g in m.groupby("t"): g = g.drop_duplicates("ts").set_index(pd.to_datetime(g.drop_duplicates("ts").ts, unit="s")).sort_index(); a = g[["bid", "ask"]].reindex(grid_.union(g.index)).ffill().reindex(grid_); r = new[new.t == t].iloc[0]; a["t"], a["d"], a["f"], a["yes"] = t, r.d, r.strike, float(r.result == "yes"); a["tau"] = ((grid_ - r.d).total_seconds() / 3600).astype(int); N.append(a.reset_index(names="time"))
n = pd.concat(N); n["bid1"], n["ask1"] = n.groupby("t").bid.shift(-1), n.groupby("t").ask.shift(-1); n["c"], n["k"] = n.d, n.tau; q = pd.concat([q, n], ignore_index=True)
f = fair8(v); j = chance(q, f); J = j[j.k.between(1, 23) & (j.d >= "2026-08-05")]; b = bets(J, .05, p="P"); b["time"] = b.d + pd.to_timedelta(b.k, unit="h")
line("frozen rule, 5 Aug to 23 Dec", b.assign(mo=b.d.dt.month), "mo"); line("   an hour later", bets(J, .05, p="P", late=True).assign(mo=lambda z: z.d.dt.month), "mo"); line("   3c worse", bets(J, .05, slip=.03, p="P").assign(mo=lambda z: z.d.dt.month), "mo"); line("   by cost", b.assign(co=pd.cut(b.cost, [0, .2, .4, .6, .8, .9, 1])), "co"); line("   23 December alone (fresh)", b[b.d == "2026-12-23"])
b2 = b.copy(); b2["pl"] -= fee(b2.cost); line("   fee charged twice", b2)
# sizes: contracts that takers bought on the same side within two hours at our price or better
T = pd.read_parquet(D / "data/trades_KXTRUEV.parquet"); s = []
for r in b.itertuples():
    z = T[(T.t == r.t) & (T.time > r.time) & (T.time <= r.time + pd.Timedelta(hours=2))]; pr = r.ask if r.side > 0 else 1 - r.bid; own = z.side.eq("yes" if r.side > 0 else "no"); c = np.where(z.side.eq("yes"), z.price, 1 - z.price); s.append(z.n[own & (c <= pr + .005)].sum())
b["avail"] = s; b.loc[b.d == "2026-12-23", "avail"] = np.nan; print("contracts others took in the 2 hours after, at our price or better: median", b.avail.median(), "share with none", round((b.avail == 0).mean(), 2), "mean", round(b.avail.mean()), "| median by month", b.groupby(b.d.dt.month).avail.median().to_dict()); line("   bets where somebody did trade there", b[b.avail > 0]); line("   bets where nobody did", b[b.avail == 0])
B = 1000.; al = pd.bdate_range("2026-08-05", "2026-12-23")
def acct(b, cap, lab):
    k = np.minimum(50 / b.cost, cap); d = (k * b.pl).groupby(b.d).sum().reindex(al).fillna(0.); r = d / B; c = r.cumsum(); dd = (c - c.cummax().clip(lower=0)).min(); w = d.resample("W").sum(); mo = d.resample("ME").sum()
    print(f"{lab:46s} $ {d.sum():+.0f} on {B:.0f}, {len(al)} days, bets {len(b)}, a year at this pace {100 * r.mean() * 252:+.0f}%, Sharpe {r.mean() / r.std() * 252 ** .5:.1f}, worst fall {-100 * dd:.1f}%, green days {100 * (d > 0).mean():.0f}% (of days with a bet {100 * (d[d != 0] > 0).mean():.0f}%), weeks {100 * (w > 0).mean():.0f}%, months {100 * (mo > 0).mean():.0f}%, worst day {100 * r.min():.1f}%, stake a day $ {(k * b.cost).sum() / len(al):.0f} | months", mo.round(0).astype(int).tolist()); return r
r = acct(b, 100, "50 dollars a bet, 100 contracts at most"); acct(b, 25, "25 contracts at most"); acct(b[b.avail > 0], b.avail[b.avail > 0], "only what others took afterwards"); acct(bets(J, .05, p="P", late=True), 100, "an hour later"); acct(bets(J, .05, slip=.03, p="P"), 100, "3c worse"); acct(b2, 100, "fee twice")
b[["d", "t", "f", "side", "time", "cost", "P", "yes", "pl", "avail"]].to_csv(D / "truev_betlist.csv", index=False); r.rename_axis("date").rename("ret").to_csv(D / "returns_truev_early_bird.csv")
# blend: quote and copper together, weights from earlier days only
z = J.copy(); ok = (z.bid > 0) & (z.ask < 1); z = z[ok].copy(); z["lm"], z["lp"] = lg(z.mid), lg(z.P); z["X"] = np.nan; ds = sorted(z.d.unique())
for i in range(20, len(ds), 5):
    tr = z[z.d < ds[i - 1]]; te = z.index[z.d.isin(ds[i:i + 5])]; u = logit.fit(tr[["lm", "lp"]], tr.yes, 5.); z.loc[te, "X"] = logit.prob(u, z.loc[te, ["lm", "lp"]])
y = z.dropna(subset=["X"]); print("blend weights at the end", np.round(u, 2), "| log loss quote", loss(y.mid, y.yes).mean().round(3), "copper", loss(y.P, y.yes).mean().round(3), "blend", loss(y.X, y.yes).mean().round(3))
for ed in (.03, .05, .1): line(f"blend edge {ed}", bets(y, ed, p="X")); line("   an hour later", bets(y, ed, p="X", late=True)); line(f"   copper alone, same rows, edge {ed}", bets(y, ed, p="P"))
rng = np.random.default_rng(22); S = []
for _ in range(100): g = bets(chance(q, fair8(v, rng=rng)).query("k >= 1 and k <= 23"), .05, p="P"); S.append(100 * g.pl.mean())
print("copper paths of other days, 100 draws: mean", np.mean(S).round(1), "c, best", np.max(S).round(1), "c, real", round(100 * b.pl.mean(), 1), "c, draws above it", int((np.array(S) >= 100 * b.pl.mean()).sum()))
