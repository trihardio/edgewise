"""Money per exchange with and without the cap, all 72 settings, other caps, sameness, corrected returns file."""
import sys; sys.path.insert(0, "scripts/research/round21/review_more_venues")
from v5_carry import *
a, b = pd.read_pickle(H + "data/c_cap.pkl"), pd.read_pickle(H + "data/c_nocap.pkl"); Ga, Gb = pd.read_pickle(H + "data/g_cap.pkl"), pd.read_pickle(H + "data/g_nocap.pkl")
for n, G, cp in (("cap", Ga, CAP), ("nocap", Gb, {})):
    r, p = c9.chain(G); E_, T = [], []
    for y in (2025, 2026):
        ex, tr = [], []; N, *g = p[y]; run2(cc.prep(int(N)), int(g[0]), int(g[1]), g[2], bool(g[3]), feas=True, dead="prev", caps=cp, expo=ex, trades=tr); e = pd.DataFrame(ex).set_index("day").fillna(0); E_.append(e.loc[str(y)]); T += [h for h in tr if cc.IDX[h["out"]].year == y]
    e = pd.concat(E_).fillna(0); print(n, "2025-26 money at each exchange, mean / 99% / max", {v: (round(100 * e[v].mean()), round(100 * e[v].quantile(.99)), round(100 * e[v].max())) for v in e}, "all", round(100 * e.sum(axis=1).mean()))
    x = np.array([h["pnl"] for h in T]); print("   trades closed 2025-26", len(x), "won", round(100 * (x > 0).mean()), "worst", [(cc.C[h["c"]], round(100 * h["pnl"], 2)) for h in sorted(T, key=lambda h: h["pnl"])[:4]])
q = lambda G: pd.DataFrame({k: [float(cc.stats(G["2021":][k], 0)[0][z]) for z in ("cagr", "dd", "sr")] + [float(cc.stats(G["2025":][k], 0)[0]["cagr"])] for k in G}, index=["cagr", "dd", "sr", "2025-26"]).T
u, v = q(Ga), q(Gb); print("72 settings, cap", u.median().round(2).to_dict(), "no cap", v.median().round(2).to_dict(), "| cap earns more in", int((u.cagr > v.cagr).sum()), "of 72; smallest and largest", round(u.cagr.min(), 1), round(u.cagr.max(), 1))
P = cc.prep(14)
for c in (.2, .25, .33, .4, .5): c9.line(f"2027 setting, cap {c}", run2(P, 10, 20, 0., True, feas=True, dead="prev", caps=dict.fromkeys(CAP, c))["2021":])
c9.line("2027 setting, Binance capped too", run2(P, 10, 20, 0., True, feas=True, dead="prev", caps=CAP | dict(bin=.33))["2021":]); c9.line("cap + leave at 5% gap", run2(P, 10, 20, 0., True, feas=True, dead="prev", caps=CAP, gapstop=.05)["2021":])
f = lambda s: s.set_axis(pd.DatetimeIndex(s.index).tz_localize(None)); a, b = f(a), f(b); l = pd.read_csv("scripts/research/round21/more_venues/returns_carry_third_per_exchange.csv", parse_dates=["date"]).set_index("date").ret; l.index = l.index.tz_localize(None) if l.index.tz else l.index
d = (a - b).resample("W").sum(); w = lambda x: x.resample("W").sum()
print("corr of mine with lab file", round(a.corr(l), 3), "weekly", round(w(a).corr(w(l)), 3), "| lab file with no cap", round(l.corr(b), 2), round(w(l).corr(w(b)), 2), "| cap less no cap weekly t", round(float(d.mean() / d.std() * len(d) ** .5), 2)); a.rename("ret").rename_axis("date").to_csv(H + "returns_carry_third_per_exchange_rebuilt.csv")
