"""The lab's lean universe lacks coins. My rule on the lab's own members, and how much the hole matters."""
import lib
from lib import *
L = np.load(H.parent / "coin_books_2/data/lean.npz", allow_pickle=True); ld = pd.DatetimeIndex(L["days"]) + pd.Timedelta(days=1); lc = [re.sub("^binance:", "", str(c)) for c in L["cols"]]; LM = pd.DataFrame(L["M"], ld, lc).reindex(index=days, columns=C).eq(True).to_numpy()
a = (days >= "2024-04-01") & (days < days[-1]); gone = [c for c in C if c not in lc and M[a][:, C.index(c)].any()]; g = np.array([c in gone for c in C]); print("member coins since April 2024 that the lab's panel lacks:", len(gone), gone, "| share of member days", {y: round(100 * float((M & g)[a & (days.year == y)].sum() / M[a & (days.year == y)].sum()), 1) for y in (2024, 2025, 2026)})
print("members equal", round(float((M & LM)[a].sum() / M[a].sum()), 3)); w = np.load(H / "data/w.npz"); bad, on = w["bad"], w["on"]; full = {"thirds": (w["B"].astype(float) + w["G"] + w["O"]) / 3, "two": (w["BG"].astype(float) + w["Gx"]) / 2}
s1 = days.get_loc(pd.Timestamp("2023-11-02")); lib.M = LM; f = {e: facts(e) for e in "BGO"}; V = {"thirds": sum(all243(f[e], s1) for e in "BGO") / 3, "two": (all243({q: rk(f["B"][q] + f["G"][q]) for q in f["B"]}, s1) + all243(facts("G", on), s1)) / 2}
for key, nm in (("thirds", "lean_all_exchanges"), ("two", "lean_two_accounts_in_one")):
    R = pd.read_csv(H.parent / f"coin_books_2/returns_{nm}.csv", index_col=0, parse_dates=True).ret; x, p, X = roll_band(ban(V[key], bad)); y, p2, X2 = roll_band(ban(full[key], bad))
    print(key, "| lab", stat(R), "\n  mine on the lab's coins", stat(x), "bands", [float(q) for q in p], "corr", round(x.corr(R), 3), "\n  mine on all coins", stat(y), "corr", round(y.corr(R), 3), "\n  fixed band 0.1%: lab's coins", stat(X[.001]["2024-07-01":]), "all coins", stat(X2[.001]["2024-07-01":]), flush=True)
    d = (y - R).dropna(); print("  largest daily gaps, all coins minus lab", [(str(i.date()), round(100 * v, 1)) for i, v in d[d.abs().nlargest(5).index].items()])
