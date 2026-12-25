"""How much money must stand on the exchange. For each cascade and size: the smallest share of the crypto money that is never liquidated, for the true path (C), the same with shorts taken away at the worst minute (D50, D100), and all at the worst prices at once (A).
Upkeep margin 3% of the positions (Binance asks 0.5 to 2.5% for small ones in liquid coins, up to 5% for thin ones). One netted account."""
from cas import *
Wf, Wl, Wb = (np.load(D / f"W_{k}.npy") for k in ("flow", "lean", "leanB")); Wl = np.where((np.abs(Wl).sum(1) > .2)[:, None], Wl, Wb); C = AF * Wf + AL * Wl; rows = []
for f in sorted((D / "m1").glob("*_klines.npz")):
    d = f.name[:10]; j, lo, hi, c = day(d); w = held(C, d)[j]; r = read(w, lo, hi, c); g = np.abs(w).sum(); rows.append(dict(d=d, **{f"{k}@{L}": 100 * (L * r[k] + .03 * L * g) for L in (2, 3) for k in ("C", "B", "D50", "D100", "A")}))
x = pd.DataFrame(rows).set_index("d"); x.round(1).to_csv(H / "e2_margin.csv"); print(x.sort_values("D100@2").tail(12).round(0).to_string()); print("nights the book needs more than 40/50/60% at 2x", {k: [int((x[k] > q).sum()) for q in (40, 50, 60)] for k in x}, len(x))
# Oct 10: mark price instead of last price, the path both ways, and the same shock on the book of every day in the half-year around it
j, lo, hi, c = day("2025-10-10", "markPriceKlines"); print("mark price 10 Oct", {k: round(100 * v, 1) for k, v in read(held(C, "2025-10-10")[j], lo, hi, c).items()})
j, lo, hi, c = day("2025-10-10"); z = pd.DataFrame([read(C[t][j], lo, hi, c) | dict(d=DAYS[t]) for t in range(DAYS.get_loc(pd.Timestamp("2025-07-01")), DAYS.get_loc(pd.Timestamp("2026-01-31")))]).set_index("d") * 100; print("Oct 10 shock on the book of any day Jul 2025 to Jan 2026"); print(z.describe(percentiles=[.05, .5, .95]).round(1).to_string())
w = held(C, "2025-10-10")[j]; path = 100 * (c @ w); L = 100 * (c @ np.maximum(w, 0)); print("minutes 21:05 to 21:45, net / long leg", [(int(5 + i), round(path[1265 + i], 1), round(L[1265 + i], 1)) for i in range(0, 41, 3)])
