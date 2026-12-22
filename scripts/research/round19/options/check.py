"""Self-checks: settlement arithmetic of a tape trade, and no signal changes when the future is cut off."""
from simple import *
i = coin("BTC").i[pd.Timestamp("2023-09-01 08:00", tz="UTC")]; T = pick("BTC", i, 28, 7); x, f = tpath("BTC", i, T, STR["STD"], info=True); C = coin("BTC"); ST = C.S[i + T]; K = f["K"]
hand = (np.maximum(ST - K[0], 0) + np.maximum(K[1] - ST, 0)) / f["S0"] + f["credit"] - f["cost"] - max(min(DFEE * ST, CAP * max(ST - K[0], 0)), min(DFEE * ST, CAP * max(K[1] - ST, 0))) / f["S0"]
print("BTC 2023-09-01", T, "days, strikes", K, "premium % of spot", round(-f["credit"] * 100, 2), "settled at", ST, "pnl %", round(x.sum() * 100, 3), "by hand", round(hand * 100, 3)); assert abs(x.sum() - hand) < 1e-9
cut = 1500; full = {c: P(signals(c)).to_numpy()[:cut] for c in ("BTC", "ETH")}
for c in full: C = coin(c); C.S = np.r_[C.S[:cut], np.full(len(C.S) - cut, 1e9)]; C.dv = np.r_[C.dv[:cut], np.full(len(C.dv) - cut, 999.)]
for c in full: assert np.array_equal(P(signals(c)).to_numpy()[:cut], full[c], equal_nan=True)
print("signals before", C.ix[cut].date(), "unchanged when later prices are scrambled")
