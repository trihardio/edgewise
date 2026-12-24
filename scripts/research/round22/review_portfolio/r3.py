"""3. Old against new forms in one simulator, and the haircuts of Filing Drift and Engine A that the lab left out."""
from own import *
R = panel(); P = pd.read_parquet(R22 / "portfolio/data/R.parquet"); P = P[P.index >= "2004-01-01"]
for c in ("lean_old", "vote_old", "fast_d", *[f"three_old{k}" for k in range(5)]): R[c] = P[c]; PLACE[c] = "cr" if c[0] == "l" else "us" if c == "fast_d" else "id"
STAND["lean_old"] = "lean_hist"
def blocks(d, n=4000, L=42, seed=3): x = d.to_numpy(); q = np.random.default_rng(seed); s = q.integers(0, len(x), (n, -(-len(x) // L))); z = x[((s[:, :, None] + np.arange(L)) % len(x)).reshape(n, -1)[:, :len(x)]].mean(1) * 36500; return [round(float(v), 1) for v in np.percentile(z, (5, 95))]
for a, (cap, fc, fu) in ACC.items():
    x = chain(R, SIX, cap, fc, fu); old = pd.concat([chain(R, ["flowc", "lean_old", "vote_old", f"three_old{k}", "engineA", "fast_d"], cap, fc, 1.5 if a == "moonshot" else fu) for k in range(5)], axis=1).mean(axis=1)
    d = np.log1p(x) - np.log1p(old); e = np.log1p(x * old.std() / x.std()) - np.log1p(old); print(f"\n{a}: round 21's six measured again {stats(old)['yr']} / {stats(old)['dd']}, gain {d.mean()*36500:+.1f} {blocks(d)}, at equal swings {e.mean()*36500:+.1f} {blocks(e)}")
    for nm, cut in (("three ordinary fits (24.0) and paid evening-out (-0.4)", 23.6), ("true share of dead (23.7), paid evening-out", 23.3), ("harsh bound (22.8), paid evening-out", 22.4)): Z = R.copy(); Z["fresh_d"] = drag(Z.fresh_d, cut); Z["engineA"] = Z.engineA - .004 / 365; print("   Filing Drift and Engine A cut:", nm, {k: float(stats(chain(Z, SIX, cap, fc, fu, 'M'))[k]) for k in ("yr", "dd", "sr")})
