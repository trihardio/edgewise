from base import *
R = panel()
for a, (menu, f, cap) in ACC.items():
    x, W = run(R, menu, f, cap); o = pd.read_csv(R19 / f"portfolio/returns_{a}.csv", index_col=0, parse_dates=True).ret
    print(a, more(x)); print("   lab file", more(o), "max abs daily gap %.1e corr %.5f" % ((x - o).abs().max(), x.corr(o)))
    xd, _ = run(R, menu, f, cap, drift=True); print("   books drift", more(xd))
    m, u = alloc(R, 2027, menu, f, cap); w = u * u.index.map(PLACE).map(m); print("   2027 money", m.round(3).to_dict(), "units", w.round(3).to_dict())
    print("   units by year", {y: (W[y][1] * W[y][1].index.map(PLACE).map(W[y][0])).round(2).to_dict() for y in W})
print("== each book, 2022 to Nov 2026, dollars")
for n in R: print(n, R[n].first_valid_index().date(), st(R[n]["2022":END].fillna(0)), "since start", st(R[n][:END].dropna()), "ann mean", round(R[n]["2022":END].mean()*36500,1))
c = R["2022":END].drop(columns=["flow1","listing1"])
print(c.rolling(5).sum().corr().round(2).to_string())
print(R["2011":END][["leaders","pyramid","state","nrank","nthree","engineA","cef"]].rolling(5).sum().corr().round(2).to_string())
