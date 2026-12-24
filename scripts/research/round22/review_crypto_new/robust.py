"""Strict chain: Gate holes, choices, leave-outs both ways, held as sold, exposures."""
from exact import *
import exact as X, eng as E_
t0 = idx >= "2024-01-01"; U = uni()
tot = pd.Series(np.nansum(L + S, 1), idx)["2023-10-11":"2026-12-21"]; mm = tot.rolling(31, center=True, min_periods=10).median(); hol = tot < .08 * mm; print("days with nearly empty liquidations by year", hol.groupby(hol.index.year).agg(["sum", "count"]).to_dict("index"))
def full(Fz, U, k=10, n=14, start="2023-11-01", quiet=False, years=(2024, 2025, 2026)):
    R = {}
    for nm, x in Fz.items(): w = smooth(daily(x, U), n); R["+" + nm] = sim(w, drift=True, a=start); R["-" + nm] = sim(-w, drift=True, a=start)
    R = pd.DataFrame(R); return choose(R, k), R
Fz = pool118(); pick, R = full(Fz, U); W = weights(Fz, U, pick); r = sim(W, drift=True); print("base        ", st(r), "gross", np.abs(W[t0]).sum(1).mean().round(2)); print(pick[2026]); np.save(D / "W_strict.npy", W.astype("float32")); r[:"2026-12-22"].rename("ret").rename_axis("date").to_csv(H / "returns_gate_crowd_strict_rebuilt_own_rounding.csv")
print("2x          ", st(sim(W, 2, drift=True))); print("day late    ", st(sim(np.vstack([W[:1] * 0, W[:-1]]), drift=True))); print("no funding  ", st(sim(W, fund=False, drift=True)))
ex = r[:"2026-12-22"]; print("without best year sharpe", {y: round(ex[ex.index.year != y].mean() / ex[ex.index.year != y].std() * 365 ** .5, 2) for y in (2024, 2025, 2026)}, "green d/w/m", [round(100 * float((((1 + ex).resample(f).prod() - 1) > 0).mean()), 1) for f in ("D", "W", "ME")], "worst d/w/m", [round(100 * float(((1 + ex).resample(f).prod() - 1).min()), 1) for f in ("D", "W", "ME")])
for k in (3, 5, 15, 20, 30): p = choose(R, k); print(f"best {k:2d}     ", st(sim(weights(Fz, U, p), drift=True)))
for n in (5, 7, 21, 28): p, _ = full(Fz, U, n=n); print(f"hold {n:2d}     ", st(sim(weights(Fz, U, p, n), drift=True)))
for a, b in ((1, 50), (1, 75), (1, 150), (1, 200), (11, 110)): u = uni(a, b); p, _ = full(Fz, u); print(f"ranks {a}-{b}", st(sim(weights(Fz, u, p), drift=True)))
L2, S2 = L.copy(), S.copy(); bad = np.isin(idx, hol.index[hol]); X.L = np.where(bad[:, None], np.nan, L); X.S = np.where(bad[:, None], np.nan, S); F2 = X.pool118(); X.L, X.S = L, S; p, _ = full(F2, U); print("holes masked", st(sim(weights(F2, U, p), drift=True)))
# leave-outs, best and worst coins alike
pc = (W * (ret - f))[t0].sum(0); od = np.argsort(-pc); print("best", [(str(cols[i]), round(100 * pc[i], 1)) for i in od[:10]]); print("worst", [(str(cols[i]), round(100 * pc[i], 1)) for i in od[-10:]])
for a, b in ((3, 0), (5, 0), (10, 0), (5, 5), (10, 10), (20, 20)):
    Q = W.copy(); Q[:, od[:a]] = 0
    if b: Q[:, od[-b:]] = 0
    print(f"without best {a} worst {b}", st(sim(Q, drift=True)))
print("long side", st(sim(np.maximum(W, 0), drift=True))); print("short side", st(sim(np.minimum(W, 0), drift=True)))
for cap in (.01, .02): print("cap", cap, st(sim(np.clip(W, -cap, cap), drift=True)))
wr = ret.copy(); lim = np.clip(ret, -.5, .5); sv = E_.ret; E_.ret = lim; print("daily moves cut at 50%", st(sim(W, drift=True))); E_.ret = sv
d = np.sort(ex.values)[::-1]; print("best 10 days sum %", (100 * d[:10].sum()).round(1), "all", (100 * d.sum()).round(1), "worst 10", (100 * d[-10:].sum()).round(1))
