"""Flow Book alone: how often a living one is stopped, how long a dead one runs. Planned paths of 5 years and the real days with the edge taken out."""
from rule import *
T = pd.read_csv(O / "plan.csv", index_col=0).loc["flowc"]; f = pd.read_parquet(O / "b1.parquet").flowc["2022":"2026-11-30"].dropna(); L = 1.25 * .145; g = np.random.default_rng(1); x = (f - f.mean()).to_numpy(); n = len(x); N, DAYS = 6000, 1825
new = g.random((N, DAYS)) < 1 / 42; new[:, 0] = True; s = g.integers(0, n, (N, DAYS)); at = np.maximum.accumulate(np.where(new, np.arange(DAYS), 0), 1); i = (np.take_along_axis(s, at, 1) + np.arange(DAYS) - at) % n
print("tested Flow: biggest fall of the sum", round(100 * (np.maximum(np.maximum.accumulate(np.cumsum(f)), 0) - np.cumsum(f)).max(), 1), "| today's fall on 30 November", round(100 * (np.cumsum(f).cummax() - np.cumsum(f)).iloc[-1], 1))
for nm, mean, hitp in (("living, plan 16.7%", .167, 0), ("living, plan, crash days", .167, .1), ("dead, -4.9%", -.049, 0), ("dead, 0%", 0, 0), ("half dead", .059, 0)):
    r = x[i] + mean / 365; r = np.where(g.random((N, DAYS)) < hitp / 365, -.27, r); c = np.cumsum(r, 1); fall = np.maximum(np.maximum.accumulate(c, 1), 0) - c; out = fall > L; first = np.where(out.any(1), out.argmax(1), 10 ** 6); print(nm, "stopped within 1 / 3 / 5 years %", [round(100 * float((first < 365 * y).mean())) for y in (1, 3, 5)], "| middle days to the stop", int(np.median(first)))
r = f.to_numpy(); acts, lostp = [], []
for d in range(181, n - 1):          # every death day from July 2022; the edge goes, the noise stays
    q = np.r_[r[:d], x[d:] - .049 / 365]; c = np.cumsum(q); fl = np.maximum(np.maximum.accumulate(c), 0) - c; k = np.flatnonzero(fl[d:] > L); acts.append(k[0] if len(k) else np.nan); lostp.append(-(np.prod(1 + q[d:d + k[0] + 1]) - 1) if len(k) else np.nan)
a = np.array(acts); e = a[:n - 181 - 730]; print("real days, edge removed: deaths with two years left", len(e), "| never stopped by November 2026", int(np.isnan(e).sum()), "| middle days", np.nanmedian(np.where(np.isnan(e), 1e6, e)), "| lost by then, middle %", round(100 * float(np.nanmedian(lostp[:len(e)])), 1))
