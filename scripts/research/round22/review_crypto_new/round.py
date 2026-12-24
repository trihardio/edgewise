"""Same rebuild with the lab's rounding of a fifth, (rank - 0.5) / n above 0.8: does the January choice then agree? Plus LAB's funding at the month's edge."""
from exact import *
import exact as X
def dly(x, U):
    x = np.where(U & np.isfinite(x), x, np.nan); n = np.isfinite(x).sum(1, keepdims=True); q_ = (pd.DataFrame(x).rank(axis=1).values - .5) / np.maximum(n, 1); w = np.where(q_ > .8, 1., 0) - np.where(q_ < .2, 1., 0); w = np.nan_to_num(np.where(np.isfinite(x), w, 0)); w[(n < 10).ravel()] = 0
    lo, sh_ = np.maximum(w, 0), np.minimum(w, 0); return .5 * lo / np.maximum(lo.sum(1, keepdims=True), 1) + .5 * sh_ / np.maximum(-sh_.sum(1, keepdims=True), 1)
X.daily = dly; U = uni(); Fz = pool118(); R = {}
for k, x in Fz.items(): w = smooth(dly(x, U)); R["+" + k] = sim(w, drift=True, a="2023-11-01"); R["-" + k] = sim(-w, drift=True, a="2023-11-01")
R = pd.DataFrame(R); p = choose(R)
for y, v in p.items(): a = R[:f"{y - 1}-12-31"]; s = (a.mean() / a.std() * 365 ** .5).sort_values(ascending=False); print(y, v, "| 9th to 13th", s.iloc[8:13].round(2).to_dict())
W = X.weights(Fz, U, p); r = sim(W, drift=True); lab = pd.read_csv(ROOT / "scripts/research/round22/crypto_new/returns_gate_crowd_strict.csv", index_col=0, parse_dates=True).ret; print("lab rounding, my choice", st(r), "corr", round(r.corr(lab), 4), "max diff", (r - lab).abs().max().round(6)); print("2x", st(sim(W, 2, drift=True)))
r[:"2026-12-22"].rename("ret").rename_axis("date").to_csv(H / "returns_gate_crowd_strict_rebuilt_lab_rounding.csv")
x = pd.read_parquet(ROOT / "data/cache/binance_vision/funding_archive/LABUSDT.parquet"); print("LAB funding at", {str(t): round(100 * float(v), 2) for t, v in x.rate.items() if str(t)[:13] in ("2026-05-01 00", "2026-06-01 00")})
