"""1. Rebuild the three accounts from the source files and compare with the lab's files, day by day. 2. Colours of days, weeks, months. 3. Paid monthly resets."""
import json
from own import *
R = panel(); A = json.load(open(R22 / "portfolio/accounts.json"))
L = pd.read_parquet(R22 / "portfolio/data/R.parquet", columns=[c for c in R if c in ("flowc", "flow1", "lean_two", "lean_hist", "vote_new1", "three_new", "engineA", "fresh_d")])
print("largest daily gap between my panel and the lab's", {n: float((R[n] - L[n].reindex(R.index)).abs().max()) for n in L}, "\nholes inside each book's own dates", {n: int(R.loc[R[n].first_valid_index():min(END, R[n].last_valid_index()), n].isna().sum()) for n in SIX}, "\nfirst and last day", {n: (str(R[n].first_valid_index().date()), str(R[n].last_valid_index().date())) for n in SIX})
f = csv(R22 / "review_coin_books_2/returns_lean_two_accounts_in_one_all_coins.csv"); print("lean_two against its reviewer's file", float((f - R.lean_two.reindex(f.index)).abs().max()))
q = pd.read_parquet(R21 / "vetoes/data/coinf_flow.parquet"); q.index = pd.DatetimeIndex(q.index).tz_localize(None).normalize(); g = (csv(R21 / "vetoes/returns_flow_v2_with_do_not_hold_list.csv") - q["base|1"])["2024":].dropna(); old = csv(R19 / "review_flowbook/rebuilt_flow_grid10.csv")
print("Flow Book with the list, rebuilt from the paper book plus the list's own gain: largest gap", float((old.add(g, fill_value=0).reindex(R.flowc.dropna().index) - R.flowc.dropna()).abs().max()), "| the list adds, points a year", round(float(g.mean() * 36500), 1))
print("Jan 2025 weights use", {n: (n if R.loc[:"2024-12-31", n].notna().sum() >= 364 else STAND.get(n)) for n in SIX})
for a, (cap, fc, fu) in ACC.items():
    I = {}; x = chain(R, SIX, cap, fc, fu, info=I); lab = csv(R22 / f"portfolio/returns_{a}.csv"); w, m = weights(R, 2027, SIX, cap, fc, fu); u = pd.Series(A[a]["units"])
    print(f"\n== {a}: mine", stats(x), "\n   lab file", stats(lab), "| largest daily gap", round(float((x - lab).abs().max()), 6), "\n   weights 2027 mine", (100 * w).round(1).to_dict(), "money", (100 * m).round(1).to_dict(), "| largest gap to accounts.json", round(float((w - u).abs().max()), 4))
    print("   colours", green(x)); mo = chain(R, SIX, cap, fc, fu, "M"); print("   paid monthly resets", stats(mo), "| colours", {k: green(mo)[k] for k in ("day", "week", "month")})
    print("   without the 2025 year colours", {k: green(x, 2025)[k] for k in ("day", "week", "month")}, "| correlations truly halved (.5, not .35)", stats(chain(R, SIX, cap, fc, fu, corr=.5))["yr"])
    if a == "aggressive": print("   money and units by year", {y: ((100 * w).round(0).astype(int).to_dict(), (100 * m).round(0).astype(int).to_dict()) for y, (w, m) in I.items()})
