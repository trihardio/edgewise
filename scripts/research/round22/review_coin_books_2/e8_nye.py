"""31 December 2025: which coin cost the lab 6.6 points and not me."""
from lib import *
L = np.load(H.parent / "coin_books_2/data/lean.npz", allow_pickle=True); ld = pd.DatetimeIndex(L["days"]) + pd.Timedelta(days=1); lc = [re.sub("^binance:", "", str(c)) for c in L["cols"]]; t = pd.Timestamp("2025-12-31"); i, j = days.get_loc(t), ld.get_loc(t)
w = np.load(H / "data/w.npz"); X = pd.Series(ban((w["B"].astype(float) + w["G"] + w["O"]) / 3, w["bad"])[i], C); D = H.parent / "coin_books_2/data"
q = {e: np.load(D / f"w_{e}_all.npz")["W"][j].astype(float) for e in "BGO"}; Y = pd.Series(sum(q.values()) / 3, lc); lr, ln = pd.Series(L["ret"][j].astype(float), lc), pd.Series(L["net"][j].astype(float), lc); r = pd.Series(R1[i], C); f = pd.Series(F[i], C)
a = (Y * ln).sort_values(); print("lab's worst", [(c, round(float(Y[c]), 4), round(100 * float(lr[c]), 1), round(100 * v, 2)) for c, v in a[:5].items()]); b = (X * (r - f)).sort_values(); print("mine worst", [(c, round(float(X[c]), 4), round(100 * float(r[c]), 1), round(100 * v, 2)) for c, v in b[:5].items()])
c = a.index[0]; o = pd.DataFrame(Z["O"], grid, C); print(c, "in my coins", c in C, "member mine", bool(M[i, C.index(c)]) if c in C else None, "lab member", bool(L["M"][j][lc.index(c)]), {e: round(float(q[e][lc.index(c)]), 4) for e in q})
if c in C:
    k_ = C.index(c); print("4h opens", o.loc["2025-12-30 20:00":"2026-01-02", c].round(4).to_dict()); print("my ratios closing 25-31 Dec", {e: np.round(Z[e][i - 6:i + 1, k_], 3).tolist() for e in ("B_ttp", "B_ls", "G_ttp", "G_ls", "O_ttp", "O_ls")}); print("my weights 26 Dec to 2 Jan", {e: np.round(w[e][i - 5:i + 3, k_], 4).tolist() for e in "BGO"}, "ban", w["bad"][i - 5:i + 3, k_].tolist(), "mine member", M[i - 5:i + 3, k_].tolist())
    print("lab weights", {e: np.round(np.load(D / f"w_{e}_all.npz")["W"][j - 5:j + 3, lc.index(c)], 4).tolist() for e in "BGO"}, "lab member", L["M"][j - 5:j + 3, lc.index(c)].tolist())
