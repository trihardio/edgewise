"""Where does the gap come from: lab forecasts against mine, lab spread against mine, in my slot book on repaired returns."""
from sim import *
W = H.parent / "wildcard" / "data"
q = pd.read_pickle(H / "data" / "pred.pkl"); r, cost = q["r"], q["cost"]
G = pd.read_pickle(W / "cef_pred.pkl"); T = pd.read_pickle(W / "cef_lgb.pkl")
labP = {"lin5": G["P"]["C5"], "lin10": G["P"]["C10"], "lgb5": T["C5"], "lgb10": T["C10"]}; labP["mix"] = sum(labP.values()) / 4 * 1.2
al = lambda x: x.reindex(index=r.index, columns=r.columns)
labP = {k: al(v) for k, v in labP.items()}; labc = al(.0005 + G["sp"].fillna(.004) / 2)
if __name__ == "__main__":
    ok = np.isfinite(labP["mix"]); print("spread median lab %.4f mine %.4f" % ((labc.where(ok).stack().median() - .0005) * 2, (cost.where(ok).stack().median() - .0005) * 2))
    y = lambda a, b: pd.Series([a.iloc[i].corr(b.iloc[i], method="spearman") for i in range(1500, len(a), 25)]).mean()
    print("rank corr mix lab/mine", round(y(labP["mix"], q["P"]["mix"]), 3))
    f1 = r.shift(-2).rolling(10).sum().shift(-9); f1 = f1.sub(f1.mean(axis=1), axis=0)
    for n, P in (("mine", q["P"]), ("lab", labP)): print(n, "rank IC by forecast", {k: round(y(v, f1), 3) for k, v in P.items()})
    for fn, P in (("mine", q["P"]), ("lab", labP)):
        for cn, c in (("mine", cost), ("lab", labc)):
            for f in ("mix", "lin5"):
                s = sim(P[f], r, c, 10, 2); print(f"forecast {fn} {f} spread {cn}", stats(s["2006":]), "2016 on", stats(s["2016":])["cagr"], "swaps/yr", round(s.attrs["swaps"] / 24))
