import sys, time, pickle; from lib import *
t0 = time.time(); X = usd(goldlag="goldlag" in sys.argv); V, ey = value(X.index); A = ["SPX", "NDX", "ITB", "GLD"]; X = X[A + ["cash"]]
SETS = [("SPX", "GLD"), ("SPX", "NDX", "GLD"), ("SPX", "GLD", "ITB"), ("SPX", "NDX", "GLD", "ITB")]
D = dial_all(X, A); T, A, mixes = weights(X, V, SETS, D); print("weights", round(time.time() - t0), flush=True)
lab = pd.read_csv(LAB / "returns_slow_dollar.csv", index_col=0, parse_dates=True).ret; bench = X.SPX.to_numpy()
for name, cost, dl in (("base", .0005, 1), ("2x", .001, 1), ("sixdays", .0005, 6)):
    if "goldlag" in sys.argv and name != "base": continue
    ch = {}
    for k in SLICES:
        rows, W, q, qm = T[k]; r, turn = simulate(X, A, rows, W, q, qm, cost, dl); r = r.mean(2); s, p = january(r, X.index, bench, 1980, X.index[int(rows[0]) + 1]); ch[k] = s
        if name == "base": print(k, stats(s, X.cash), "picks", {str(COMBOS[j]): sum(v == j for v in p.values()) for j in set(p.values())}, "turn/yr", round(float(turn[6].mean()), 2), flush=True)
    c = pd.DataFrame(ch).mean(axis=1); print(name, stats(c, X.cash), "2004+", stats(c["2004":], X.cash), "2015+", stats(c["2015":], X.cash)); 
    if name == "base":
        print("years", years(c)); d = pd.concat([c, lab], axis=1).dropna(); print("corr lab", round(d.corr().iloc[0, 1], 4), "lab", stats(lab, X.cash)); c.rename("ret").rename_axis("date").to_csv(ME / f"data/dollar{'_goldlag' if 'goldlag' in sys.argv else ''}.csv")
        dy = ((1 + d).groupby(d.index.year).prod() - 1); print("max yearly gap", ((dy.iloc[:, 0] - dy.iloc[:, 1]) * 100).round(1).abs().nlargest(6).to_dict())
b = X.SPX["1980":]; print("SPX", stats(b, X.cash), "since2015", stats(b["2015":], X.cash)); pickle.dump((X, V, D, T, mixes), open(ME / "data/dollar.pkl", "wb")) if len(sys.argv) == 1 else None
