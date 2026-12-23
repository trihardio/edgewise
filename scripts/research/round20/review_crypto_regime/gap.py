"""Where does the gap to the lab come from? Swap one ingredient at a time (lab files read only)."""
from book import *
CR = H.parent / "crypto_regime/data"; T = load(); T = T[T.cr_pre.notna()].reset_index(drop=True); P = paths(T)
mine = load_state(); ls = pd.read_parquet(CR / "state_all.parquet").p; ls.index = ls.index.tz_localize(U); ls = ls.shift(-1, freq="D")  # the lab's row is already shifted by a day
j = pd.concat([mine, ls], axis=1).dropna()["2021":]; j.columns = ["mine", "lab"]; print("state corr", round(j.corr().iloc[0, 1], 3), "days >= .6 mine", int((j.mine >= .6).sum()), "lab", int((j.lab >= .6).sum()), "both", int(((j.mine >= .6) & (j.lab >= .6)).sum()))
b = j.mine >= .6; c = j.lab >= .6; d = b != c; print("days that differ by year", d.groupby(d.index.year).sum().to_dict(), "median |gap| on them", round((j.mine - j.lab).abs()[d].median(), 3))
dv = {c: dvol_rank(c) for c in ("BTC", "ETH")}; r = daily(T, P, picked(T, mine, dv)); r2 = daily(T, P, picked(T, ls, dv)); print("my trades, my state ", stat(r)); print("my trades, lab state", stat(r2))
L = pd.read_csv(H.parent / "crypto_regime/returns_as_one_seller.csv", index_col=0, parse_dates=True).ret; L.index = L.index.tz_localize(U); print("lab file            ", stat(L))
for n, x in (("mine", r), ("lab state", r2)): k = pd.concat([x["2021":], L], axis=1).dropna(); print(n, "daily corr", round(k.corr().iloc[0, 1], 3), "weekly", round(((1 + k).resample("W-FRI").prod() - 1).corr().iloc[0, 1], 3))
r2["2021":].rename("ret").to_csv(H / "data/mine_labstate.csv")
