"""Last checks: Recovery Leaders with all versions in one account (dealt to other stocks, trades, windows, over bills, without the best year) and the report flag on top of the live do-not-hold list in the three books. Writes returns_recovery_all_versions.csv, returns_three_books_flag.csv, data/flag_today.csv."""
from recovery import *
import eyflag as E
s = setup(); S = np.load(ME / "data/rec_mean.npy").astype("float64"); aW = np.load(ME / "data/rec_aw.npy"); cash = s.ser(s.rate); y0 = "2013"; fills(s, "mean"); z = s.account(S, band=.005); r = z["ret"]; r2 = s.account(S, band=.005, cx=2.)["ret"]; o = s.account(aW)["ret"]
line("all versions, one account", r, o, y0); line("as written", o, None, y0); x = (r - cash)[y0:]; print("over bills: Sharpe", round(x.mean() / x.std() * 243 ** .5, 2), "2x costs", round((r2 - cash)[y0:].mean() / r2[y0:].std() * 243 ** .5, 2), "as written", round((o - cash)[y0:].mean() / o[y0:].std() * 243 ** .5, 2), "bills", round(st(cash, None, y0)["cagr"], 1))
d = r[y0:] * o[y0:].std() / r[y0:].std() - o[y0:]; print("t against as written at equal swings", round(d.mean() / d.std() * len(d) ** .5, 1)); k = r[y0:]; k = k[k.index.year != 2025]; print("without 2025", round(100 * ((1 + k).prod() ** (243 / len(k)) - 1), 1), "since 2022", {n: st(v, None, "2022") for n, v in (("all", r), ("as written", o))})
w = r[y0:]; print("green days", round(100 * (w > 0).mean()), "weeks", round(100 * ((1 + w).resample("W").prod() > 1).mean()), "months", round(100 * ((1 + w).resample("ME").prod() > 1).mean()), "worst day", round(100 * w.min(), 1), w.idxmin().date()); print("by year 2x", yrs(r2, y0))
n = s.names; on_ = window(s, 90, "ihsg") | window(s, 90, "br"); e = np.flatnonzero(np.diff(np.r_[0, on_[s.at("2013-01-01"):].astype(int)]) == 1); print("windows opened since 2013:", len(e), "days in one", int(on_[s.at("2013-01-01"):].sum()))
T = []                                                     # trades of the rule as written, next open to next open, costs in
for j in np.flatnonzero(aW.any(0)):
    h = np.r_[0, (aW[:, j] > 0).astype(int), 0]; a, b = np.flatnonzero(np.diff(h) == 1), np.flatnonzero(np.diff(h) == -1)
    for u, v in zip(a, b):
        if s.yr[u] < 2013 or v + 1 >= s.T: continue
        q = np.asarray(s.a["O"][:, j]); i, k2 = q[u + 1], q[min(v + 1, s.T - 1)]
        if np.isfinite(i) and np.isfinite(k2) and i > 0: g = k2 / i - 1 - .004 - 2 * s.a["tk"][u, j] / i; T.append((s.days[u], g, 3 * s.a["a14"][u, j] / s.C_[u, j]))
T = pd.DataFrame(T, columns=["day", "g", "risk"]); print("trades as written", len(T), "days", T.day.nunique(), "won %", round(100 * (T.g > 0).mean(), 1), "average %", round(100 * T.g.mean(), 1), "average R", round((T.g / T.risk).mean(), 2))
rng = np.random.default_rng(12); Z = []
for i in range(30):
    X = np.zeros_like(S)
    for y in range(2012, 2027):
        t = np.flatnonzero(s.yr == y); c = np.flatnonzero(s.pool[t].mean(0) > .5); p = np.arange(s.N); p[c] = rng.permutation(c); X[np.ix_(t, p)] = S[t]
    Z.append(st(s.account(X, band=.005)["ret"], None, y0))
Z = pd.DataFrame(Z); print("the same wishes dealt to other liquid stocks (30): a year", Z.cagr.mean().round(1), "best", Z.cagr.max().round(1), "Sharpe", Z.sh.mean().round(2), "best", Z.sh.max().round(2))
r["2013":].rename("ret").round(8).to_csv(ME / "returns_recovery_all_versions.csv", index_label="date")
Q = [pd.read_csv(ME / f"returns_{b}_flag.csv", index_col=0, parse_dates=True).ret for b in ("rescue", "events", "opener")]; P = sum(q.reindex(Q[0].index).fillna(0) for q in Q) / 3; P.rename("ret").round(8).to_csv(ME / "returns_three_books_flag.csv", index_label="date"); print("three books with the flag by year", yrs(P, "2019"), "green days", round(100 * (P > 0).mean()), "weeks", round(100 * ((1 + P).resample("W").prod() > 1).mean()), "months", round(100 * ((1 + P).resample("ME").prod() > 1).mean()), "worst day", round(100 * P.min(), 1), P.idxmin().date())
for b in ("rescue", "events", "opener"):
    q = pd.read_parquet(ME / f"data/ey_{b}.parquet")["2021":].fillna(0); a, c, l, lv = (st(q[k], None, "2021") for k in ("base", "vote", "live", "live+vote")); print(b, "since 2021: base", round(a["cagr"], 1), "flag", round(c["cagr"], 1), "live list", round(l["cagr"], 1), "live list + flag", round(lv["cagr"], 1), "Sharpe", [round(float(m["sh"]), 2) for m in (a, c, l, lv)])
L = pd.read_parquet(ME / "data/ey.parquet"); m = E.vote(L, s.days, [x[:4] for x in n]); t = s.T - 1; f = np.flatnonzero(m[t] & s.pool[t]); print("last session", s.days[t].date(), "flagged and liquid", len(f), "of", int(s.pool[t].sum()), "newest report", L.d0.max().date()); pd.DataFrame(dict(code=[n[j][:4] for j in f])).to_csv(ME / "data/flag_today.csv", index=False)
print("reports flagged since July 2019", int((L[L.d0 >= "2019-07-01"].r < .2).sum()), "filing days", L[(L.d0 >= "2019-07-01") & (L.r < .2)].d0.nunique())
