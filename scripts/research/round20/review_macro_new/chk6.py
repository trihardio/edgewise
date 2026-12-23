"""Lab against reviewer by part and year; price-limit days; contract sizes; the last 18 months; final corrected book and its file."""
import ast, book, chk4
from roll import *
book.daily = chk4.released
V, legs = versions(crop_features(cmap=CROP | {"WHEAT": "allwheat"})); P, info = choose(V, legs); B10, B1 = combine(P, legs); y = book_pnl(B1, legs)["1998":]; y2 = book_pnl(B1, legs, 2)["1998":]
print("final rebuild", stat(y), "2x", stat(y2), "gross", round(B1["1998":].abs().sum(axis=1).mean(), 2)); print(yearly(y)); print("10% risk", stat(book_pnl(B10, legs)["1998":]))
wk = y.resample("W").sum(); print("weeks up", round((wk > 0).mean(), 3), "since 2025-07", round(100 * ((1 + y["2025-07":]).prod() - 1), 1), "%; periods", {a: round(sr(y[a:b]), 2) for a, b in (("1998", "2004"), ("2005", "2009"), ("2010", "2014"), ("2015", "2019"), ("2020", "2022"), ("2023", "2026"))})
lab = pd.read_csv(LD.parent / "returns_physical_book.csv", parse_dates=["date"]).set_index("date").ret; print("corr with lab", round(y.corr(lab), 3), "lab periods", {a: round(sr(lab[a:b]), 2) for a, b in (("1998", "2004"), ("2005", "2009"), ("2010", "2014"), ("2015", "2019"), ("2020", "2022"), ("2023", "2026"))})
w = pd.read_parquet(LD / "phys_weights.parquet"); w.columns = pd.MultiIndex.from_tuples([c if isinstance(c, tuple) else ast.literal_eval(c) for c in w.columns]); w.index = pd.to_datetime(w.index).astype("datetime64[ns]"); B = baskets(); NM = {"US": "us", "CANADA": "ca", "COAL": "coal", "PIPES": "pipe", "USERS": "user", "UTIL": "util"}
g = {}
for p, i in w.columns: r = B[NM[i]][0] - B[NM[i]][2].shift(1) * B[NM[i]][1] if i in NM else R0.reindex(DAYS)["GAS_US" if i == "GAS" else i]; g.setdefault(p, []).append((w[p, i].reindex(DAYS).ffill(limit=3) * r).fillna(0))
g = pd.DataFrame({p: sum(v) for p, v in g.items()}); print("lab gross gain by part %", (100 * g.groupby(g.index.year).sum()).round(0).astype(int).loc[[2007, 2010, 2014, 2020, 2022, 2024, 2025, 2026]].T.to_string())
cols = list(B1); r = allret(cols, legs); c, hold, s = allcost(cols); a = B1.where(B1.abs().sum(axis=1) > 0, 0); own = {}
for p in P: Tt = P[p]; own[p] = (100 * ((B1[[x for x in Tt if x in B1]].shift(2) * r[[x for x in Tt if x in B1]]).fillna(0).sum(axis=1)).groupby(DAYS.year).sum())
# price-limit days: a crop that moved over 4.4% on the fill day keeps its old weight
W = B1.copy(); L = [x for x in CROP if x in W]; h = W.shift(1); lim = R0.reindex(DAYS)[L].abs() > .044; hh = h[L].where(~lim).ffill(); h[L] = hh; q = book_pnl(h.shift(-1), legs)["1998":]; print("crop fills blocked on days over 4.4%", int(lim["1998":].sum().sum()), stat(q))
print("weights now", B1.ffill().iloc[-1].loc[lambda x: x.abs() > .002].round(3).to_dict())
for acct in (1e5, 1e6): n = META.notional.reindex([x for x in CROP]); x = B1[list(n.index)]["2015":].abs() * acct / n; print("account", int(acct), "share of crop-days under half a contract", round(float((x[x > 0] < .5).stack().loc[lambda s: s.index.isin(x[x > 0].stack().index)].mean()), 2))
y.rename("ret").rename_axis("date").to_csv(D.parent / "returns_physical_book_rebuilt_allwheat.csv")
f = lambda q: round(sr(q[(q.index < "2020") | (q.index >= "2023")]), 2); print("without 2020-22: mine", f(y), "lab", f(lab), "| last 4 years 2023-26 a year %", round(stat(y["2023":])["cagr"], 1), round(stat(lab["2023":])["cagr"], 1), "| last 24 months", round(sr(y["2025":]), 2), round(sr(lab["2025":]), 2))
