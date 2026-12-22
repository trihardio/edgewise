"""Trades that could never be sold (stock suspended or locked to the end of the window) are booked at the last price above; here they are booked at -90%."""
from idx_state import *
P = {int(k): v for k, v in json.load(open(HERE / "data/state_picks.json")).items()}; ys = range(2023, 2027) if OFF else range(2008, 2027); n = len(Z["O"])
for v in X:
    Q = B.q["X_" + v]; k = np.isfinite(Q[:, 0]); t, j = Q[k, 1].astype(int), E[k, 1]; bad = (~np.isfinite(Z["O"][t, j]) | Z["nosell"][t, j]) & (t < n - 1); w = np.where(k)[0][bad]; print(v, "stuck", len(w), "of", k.sum(), "stocks", len(set(E[w, 1])), end=" | "); Q[w, 2] = -.9
r = join(grid("state", cols=sorted(set(sum((P[y] for y in ys), []))), start="2022-12-01" if OFF else "2003-01-01"), P, ys); print("\nstuck at -90%:", OFF or "yahoo", fmt(r), yr(r))
